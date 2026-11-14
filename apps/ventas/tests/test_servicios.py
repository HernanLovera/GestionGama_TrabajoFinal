"""
Pruebas del punto de contacto que ventas le ofrece a inventario — Gestión Gama.

Pruebas unitarias (paso 5 del plan): si un producto está en una reserva
pendiente (DEP-03), que inventario consulta antes de dar de baja un producto.
La integración con la baja es CP-108, en las pruebas del modelo de inventario.

Fuentes: CU-03 paso 4, DEP-03 y las decisiones del autor D-51, D-311 y D-349.

Las reservas se crean directamente en la base: todavía no hay una operación que
las cree (llegan con el módulo de clientes).
"""

import pytest

from apps.inventario.models import ProductoEmpaquetado
from apps.ventas.models import ItemReserva, Reserva
from apps.ventas.servicios import producto_en_reserva_pendiente

from .conftest import datos_item, datos_reserva


def reservar(cliente, numero, estado, producto):
    """Crea la reserva RVA-0000000N en el estado indicado, con un item del producto."""
    reserva = Reserva.objects.create(
        **datos_reserva(cliente, cod_reserva=f"RVA-0000000{numero}", estado=estado)
    )
    ItemReserva.objects.create(reserva=reserva, **datos_item(producto))


# ############################################################################
# 13. PUNTO DE CONTACTO CON INVENTARIO — CU-03, DEP-03, D-349
# ############################################################################


class TestProductoEnReservaPendiente:
    def test_solo_una_reserva_pendiente_cuenta(self, cliente, datos_paquete, tornillo):
        """[CP-655]"""
        tor002, tor003 = (
            ProductoEmpaquetado.crear(**dict(datos_paquete, cod_producto=codigo, nombre=codigo))
            for codigo in ("TOR002", "TOR003")
        )
        reservar(cliente, 1, "Pendiente", tornillo)
        reservar(cliente, 2, "Confirmada", tor002)
        reservar(cliente, 3, "Anulada", tor002)

        assert producto_en_reserva_pendiente(tornillo) is True
        assert producto_en_reserva_pendiente(tor002) is False
        assert producto_en_reserva_pendiente(tor003) is False

    @pytest.mark.parametrize("reservado", ["fraccionado", "paquete"])
    def test_el_paquete_y_su_fraccionado_por_separado(
        self, cliente, cemento, cemento_fraccionado, reservado
    ):
        """[CP-656]"""
        producto, otro = (cemento_fraccionado, cemento)
        if reservado == "paquete":
            producto, otro = (cemento, cemento_fraccionado)
        reservar(cliente, 1, "Pendiente", producto)

        assert producto_en_reserva_pendiente(producto) is True
        assert producto_en_reserva_pendiente(otro) is False
