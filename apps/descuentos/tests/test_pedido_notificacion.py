"""
Pruebas del pedido de la notificación de las promociones a los clientes —
Gestión Gama.

Pruebas de integración del modelo y la tarea diaria de descuentos (paso 4 del
plan de clientes): descuentos le pide a clientes que notifique una promoción
cada vez que un descuento empieza a aplicarse.

Fuentes: CU-112 paso 1, RNF-06 y la decisión del autor D-455 (en
docs/Descuentos/pruebas/PRUEBAS_descuentos_modelos.md, sección 28).

El punto de contacto de clientes, notificar_promocion, se simula: es la
frontera entre los dos módulos (D-43, D-464), y estas pruebas verifican solo
con qué descuento se lo llama.
"""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.descuentos.tasks import revisar_descuentos
from apps.inventario.models import ProductoEmpaquetado

# ---------------------------------------------------------------------------- ayudas


@pytest.fixture
def pedidos():
    """El punto de contacto de clientes, simulado: registra con qué descuento se lo llama."""
    with patch("apps.clientes.servicios.notificar_promocion") as simulado:
        yield simulado


def pedidos_de(simulado):
    """Los descuentos (por su id) con los que se pidió la notificación, en orden."""
    return [llamada.args[0].pk for llamada in simulado.call_args_list]


@pytest.fixture
def latex(datos_paquete):
    """
    LAT004 "Latex interior 4 L", expirable, stock 60, con el descuento por
    expiración "Vencimiento latex" (25 %, 10 días de anticipación).
    """
    producto = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("60"),
        )
    )
    return DescPorExpiracion.crear("Vencimiento latex", 25, 10, producto)


def d(valor):
    return Decimal(valor)


# ############################################################################
# 28. PEDIDO DE LA NOTIFICACIÓN DE PROMOCIONES — CU-112, RNF-06, D-455
# ############################################################################


@freeze_time("2026-02-15")
class TestPedidoDeNotificacionDePlazos:
    def test_alta_de_un_plazo_que_se_aplica_hoy(self, paquete, otro_paquete, pedidos):
        """[CP-890]"""
        verano = DescPorPlazo.crear([paquete, otro_paquete], "Verano", 20, 1, 1, 31, 3)
        assert pedidos_de(pedidos) == [verano.pk]

        DescPorPlazo.crear([paquete], "Invierno", 10, 1, 6, 31, 8)
        assert pedidos_de(pedidos) == [verano.pk]

    def test_activar_un_plazo(self, paquete, pedidos):
        """[CP-891]"""
        verano = DescPorPlazo.crear([paquete], "Verano", 20, 1, 1, 31, 3).desactivar()
        invierno = DescPorPlazo.crear([paquete], "Invierno", 10, 1, 6, 31, 8).desactivar()
        pedidos.reset_mock()

        verano.activar()
        assert pedidos_de(pedidos) == [verano.pk]

        verano.desactivar()
        assert pedidos_de(pedidos) == [verano.pk]
        verano.activar()
        assert pedidos_de(pedidos) == [verano.pk, verano.pk]

        invierno.activar()
        assert pedidos_de(pedidos) == [verano.pk, verano.pk]


class TestPedidoDeNotificacionDeLaTareaDiaria:
    def test_la_tarea_diaria_y_los_plazos(self, paquete, pedidos):
        """[CP-892]"""
        with freeze_time("2026-04-01"):
            DescPorPlazo.crear([paquete], "Verano", 20, 1, 1, 31, 3)
            otono = DescPorPlazo.crear([paquete], "Otoño", 15, 1, 4, 30, 6)
            DescPorPlazo.crear([paquete], "Febrero", 5, 1, 2, 28, 2)
        pedidos.reset_mock()

        revisar_descuentos(date(2026, 4, 1))
        assert pedidos_de(pedidos) == [otono.pk]

        revisar_descuentos(date(2026, 4, 2))
        assert pedidos_de(pedidos) == [otono.pk]

    def test_la_tarea_diaria_y_los_lotes(self, latex, pedidos):
        """[CP-895]"""
        latex.producto.cargar_lotes(
            [(d("20"), date(2026, 11, 15)), (d("40"), date(2026, 11, 21))],
            fecha=date(2026, 11, 10),
        )
        pedidos.reset_mock()

        revisar_descuentos(date(2026, 11, 10))
        assert pedidos_de(pedidos) == []

        revisar_descuentos(date(2026, 11, 11))
        assert pedidos_de(pedidos) == [latex.pk]

        revisar_descuentos(date(2026, 11, 12))
        assert pedidos_de(pedidos) == [latex.pk]


class TestPedidoDeNotificacionDeLaExpiracion:
    HOY = date(2026, 11, 10)

    def test_carga_de_lotes(self, latex, pedidos):
        """[CP-893]"""
        latex.producto.cargar_lotes([(d("60"), date(2026, 12, 30))], fecha=self.HOY)
        pedidos.reset_mock()
        cargas = [
            # El lote del 15/11 entra en la anticipación.
            ([(d("40"), date(2026, 12, 30)), (d("20"), date(2026, 11, 15))], 1),
            # Sin cambios.
            ([(d("40"), date(2026, 12, 30)), (d("20"), date(2026, 11, 15))], 1),
            # El lote de la anticipación suma unidades.
            ([(d("30"), date(2026, 12, 30)), (d("30"), date(2026, 11, 15))], 2),
            # El lote de la anticipación pierde unidades.
            ([(d("50"), date(2026, 12, 30)), (d("10"), date(2026, 11, 15))], 2),
            # Entra otro lote.
            (
                [
                    (d("10"), date(2026, 12, 30)),
                    (d("30"), date(2026, 11, 15)),
                    (d("20"), date(2026, 11, 18)),
                ],
                3,
            ),
        ]

        for lotes, esperados in cargas:
            latex.producto.cargar_lotes(lotes, fecha=self.HOY)
            assert pedidos_de(pedidos) == [latex.pk] * esperados, lotes

    def test_modificar_los_dias_de_anticipacion(self, latex, pedidos):
        """[CP-894]"""
        latex.producto.cargar_lotes([(d("60"), date(2026, 11, 25))], fecha=self.HOY)
        pedidos.reset_mock()

        latex.modificar("Vencimiento latex", 25, 12, fecha=self.HOY)
        assert pedidos_de(pedidos) == []

        latex.modificar("Vencimiento latex", 25, 20, fecha=self.HOY)
        assert pedidos_de(pedidos) == [latex.pk]

        latex.modificar("Vencimiento latex", 25, 25, fecha=self.HOY)
        latex.modificar("Vencimiento latex", 30, 25, fecha=self.HOY)
        assert pedidos_de(pedidos) == [latex.pk]
