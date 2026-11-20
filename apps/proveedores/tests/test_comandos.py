"""
Pruebas de lo que el comando de datos de ejemplo del inventario hace con el
módulo de Proveedores — Gestión Gama.

Pruebas de integración: ejecutan el comando sobre la base de prueba, como
CP-536 de descuentos, y verifican lo que queda (D-991).

Fuentes: las decisiones del autor D-280 y D-990.
"""

import os
from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.db import DatabaseError

from apps.inventario.models import ProductoEmpaquetado
from apps.proveedores.models import (
    ArchivoExcel,
    CatalogoPrecios,
    Consulta,
    ItemCatalogoPrecios,
    ItemConsulta,
    Proveedor,
    RespuestaProveedor,
)

from .catalogos import xlsx
from .conftest import DATOS_VALIDOS
from .test_models import consulta_a

# Una parte del catálogo de artículos, como en las pruebas de descuentos.
UNA_PARTE = "150"

# Lo que borra la limpieza en el último paso: los tamaños.
TAMANOS = "apps.inventario.management.commands.poblar_inventario.Tamano"

TODO_LO_DE_PROVEEDORES = (
    Proveedor,
    CatalogoPrecios,
    ItemCatalogoPrecios,
    ArchivoExcel,
    Consulta,
    RespuestaProveedor,
    ItemConsulta,
)


@pytest.fixture(autouse=True)
def media_temporal(settings, tmp_path):
    """Los archivos que se guardan van a una carpeta temporal de la prueba."""
    settings.MEDIA_ROOT = str(tmp_path)
    return tmp_path


@pytest.fixture
def con_proveedores(db):
    """
    El inventario (una parte del catálogo); Pérez, con su catálogo de
    lista_perez.xlsx (un producto del inventario), y la consulta CON-00000001
    a Pérez. Devuelve dónde quedó el archivo en el disco.
    """
    call_command("poblar_inventario", "--cantidad", UNA_PARTE, stdout=StringIO())
    producto = ProductoEmpaquetado.objects.order_by("pk").first()
    perez = Proveedor.crear(
        **DATOS_VALIDOS,
        archivo=xlsx([("PER0001", producto.nombre, 1000)]),
    )
    consulta_a(None, [perez], [(producto, 20)], automatica=True)
    archivo = ArchivoExcel.objects.get().archivo.path
    assert os.path.exists(archivo)
    return archivo


# ############################################################################
# 23. LIMPIAR EL INVENTARIO — D-280, D-990
# ############################################################################


@pytest.mark.django_db
class TestLimpiarElInventario:
    def test_limpiar_el_inventario_borra_tambien_lo_de_proveedores(
        self, con_proveedores, django_capture_on_commit_callbacks
    ):
        """[CP-1832]"""
        salida = StringIO()
        # Los archivos se borran del disco cuando termina bien la limpieza.
        with django_capture_on_commit_callbacks(execute=True):
            call_command("poblar_inventario", "--limpiar", "--cantidad", UNA_PARTE, stdout=salida)

        for modelo in TODO_LO_DE_PROVEEDORES:
            assert not modelo.objects.exists(), modelo
        assert not os.path.exists(con_proveedores)
        assert "proveedores" in salida.getvalue().lower()
        assert ProductoEmpaquetado.objects.exists()

    def test_limpiar_el_inventario_borra_tambien_los_pedidos(
        self, con_proveedores, django_capture_on_commit_callbacks
    ):
        """[CP-1958]"""
        from decimal import Decimal

        from django.utils import timezone

        from apps.pedidos.models import ItemPedido, Pedido

        # La consulta, respondida, terminó en un pedido a Pérez con su producto.
        consulta = Consulta.objects.get()
        Consulta.objects.filter(pk=consulta.pk).update(estado="Respondida")
        respuesta = consulta.respuestas.get()
        pedido = Pedido.objects.create(
            cod_pedido="PED-00000001",
            usuario=None,
            es_automatico=True,
            proveedor=respuesta.proveedor,
            estado_pedido="Pendiente",
            fecha_hora_creacion=timezone.now(),
            consulta=consulta,
        )
        ItemPedido.objects.create(
            pedido=pedido,
            producto=respuesta.items.get().producto,
            cantidad=20,
            precio_total_compra=Decimal("20000.00"),
        )
        salida = StringIO()

        with django_capture_on_commit_callbacks(execute=True):
            call_command("poblar_inventario", "--limpiar", "--cantidad", UNA_PARTE, stdout=salida)

        assert not Pedido.objects.exists() and not ItemPedido.objects.exists()
        for modelo in TODO_LO_DE_PROVEEDORES:
            assert not modelo.objects.exists(), modelo
        assert "Eliminados 1 pedidos, 1 proveedores, " in salida.getvalue()
        assert ProductoEmpaquetado.objects.exists()

    def test_si_la_limpieza_falla_no_se_pierde_nada(
        self, con_proveedores, django_capture_on_commit_callbacks
    ):
        """[CP-1833]"""
        with (
            patch(TAMANOS) as tamanos,
            django_capture_on_commit_callbacks(execute=True),
            pytest.raises(DatabaseError),
        ):
            tamanos.objects.all.return_value.delete.side_effect = DatabaseError("sin conexión")
            call_command(
                "poblar_inventario", "--limpiar", "--cantidad", UNA_PARTE, stdout=StringIO()
            )

        for modelo in TODO_LO_DE_PROVEEDORES:
            assert modelo.objects.exists(), modelo
        assert Proveedor.objects.get().nombre_proveedor == "Distribuidora Pérez S.R.L."
        assert os.path.exists(con_proveedores)
