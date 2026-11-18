"""
Pruebas de las operaciones de la reserva — Gestión Gama.

Pruebas unitarias del modelo (paso 10a del plan): cancelar una reserva
pendiente, que no cambie nada más, que una reserva anulada o confirmada no se
cancele, que la reserva en memoria quede como la de la base, y dos
cancelaciones simultáneas.

Fuentes: CU-81, CO-93, CO-94, el DSD de CO-94 y las decisiones del autor D-311,
D-312, D-313, D-349 y D-405.

Las reservas se crean directamente en la base: todavía no hay una operación que
las cree (D-314). La reposición automática es la frontera con el módulo de
pedidos y se simula (D-43).
"""

import threading
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import Reserva
from apps.ventas.servicios import producto_en_reserva_pendiente

from .conftest import en_noviembre, reservar

YA_ANULADA = "La reserva ya está anulada."
YA_CONFIRMADA = "La reserva ya fue confirmada."


def d(valor):
    """Decimal a partir de un texto: d("2.5")."""
    return Decimal(valor)


def datos(reserva):
    """Código, cliente, fecha y hora, estado e importes de la reserva."""
    return (
        reserva.cod_reserva,
        reserva.cliente_id,
        reserva.fecha_hora,
        reserva.estado,
        reserva.subtotal,
        reserva.descuento_total,
        reserva.precio_total,
    )


def en_la_base(reserva):
    """Los datos de la reserva, leídos de la base."""
    return datos(Reserva.objects.get(pk=reserva.pk))


def items(reserva):
    """Los items de la reserva, leídos de la base, como tuplas comparables."""
    return [
        (
            item.producto_id,
            item.descuento_id,
            item.cod_producto,
            item.nombre_producto,
            item.tipo_producto,
            item.cantidad,
            item.precio_unit,
            item.porcentaje_desc,
            item.sub_total,
            item.descuento_monto,
            item.precio_total,
        )
        for item in Reserva.objects.get(pk=reserva.pk).items.order_by("pk")
    ]


def stock(producto):
    """El stock del producto, leído de la base."""
    return Producto.objects.get(pk=producto.pk).cant_stock


def rechazo(reserva):
    """Intenta cancelar la reserva, que debe rechazarse, y devuelve el error."""
    with pytest.raises(ValidationError) as error:
        reserva.cancelar()
    return error.value


def en_otra_conexion(funcion):
    """
    Ejecuta la función en otro hilo, con su propia conexión a la base. Devuelve
    el hilo y un diccionario donde queda lo que devolvió ("resultado") o el
    error ("error").
    """
    salida = {}

    def correr():
        try:
            salida["resultado"] = funcion()
        except Exception as error:  # noqa: BLE001
            salida["error"] = error
        finally:
            connection.close()

    hilo = threading.Thread(target=correr)
    hilo.start()
    return hilo, salida


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica") as simulador:
        yield simulador


@pytest.fixture
def tor001(datos_paquete):
    """TOR001: precio de compra 100,00, precio de venta 224,00, stock 40."""
    return ProductoEmpaquetado.crear(**dict(datos_paquete, precio_compra=d("100.00")))


@pytest.fixture
def verano(tor001):
    """Descuento por plazo "Verano" del 20 % sobre TOR001."""
    return DescPorPlazo.crear([tor001], "Verano", 20, 1, 1, 31, 3)


@pytest.fixture
def cem001f(datos_paquete):
    """
    CEM001F, fraccionado por peso de la bolsa CEM001 de 25 kg: 89,60 el kg. Se
    fraccionan 2 bolsas: CEM001F queda con 50 kg.
    """
    bolsa = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=d("25"),
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=d("12"),
            umbral_minimo=5,
        )
    )
    _, fraccionado, _ = bolsa.fraccionar(2)
    return fraccionado


@pytest.fixture
def base(cliente, tor001, verano, cem001f):
    """La precondición común: Juan Pérez, TOR001 con "Verano" y CEM001F."""
    return cliente


@pytest.fixture
def lat001(datos_paquete):
    """
    LAT001 (expirable, precio de venta 224,00) con "Liquidación látex" (30 %,
    5 días) y stock 16: el lote A de 6 vence el 30/11 y el B de 10 el 06/12.
    """
    producto = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Látex interior 4 L",
            cod_producto="LAT001",
            es_expirable=True,
            precio_compra=d("100.00"),
            cant_stock=d("16"),
        )
    )
    descuento = DescPorExpiracion.crear("Liquidación látex", 30, 5, producto)
    descuento.producto.cargar_lotes(
        [(d("6"), date(2026, 11, 30)), (d("10"), date(2026, 12, 6))], fecha=date(2026, 11, 3)
    )
    return producto


def lotes(producto):
    """Los lotes del producto, leídos de la base, como (unidades, vencimiento)."""
    descuento = DescPorExpiracion.objects.get(producto=producto)
    return [(lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()]


def pendiente(cliente, tor001, verano, numero=1, estado="Pendiente"):
    """La reserva RVA-<numero> de 2 unidades de TOR001 con "Verano": total 358,40."""
    return reservar(numero, cliente, en_noviembre(3, 10), estado, [(tor001, verano, d("2"))])


# ############################################################################
# 19. CANCELAR LA RESERVA — CU-81, CO-93, CO-94, D-405
# ############################################################################


# Dentro de las 48 horas de las reservas, que son del 03/11 a las 10:00.
@freeze_time(en_noviembre(4, 10))
class TestCancelarLaReserva:
    def test_cancelar_una_reserva_pendiente(self, base, tor001, verano):
        """[CP-792]"""
        reserva = pendiente(base, tor001, verano)

        cancelada = reserva.cancelar()

        assert cancelada.pk == reserva.pk
        assert cancelada.cod_reserva == "RVA-00000001"
        assert cancelada.estado == "Anulada"
        assert en_la_base(reserva)[3] == "Anulada"

    def test_cancelar_no_cambia_el_resto(self, base, tor001, verano, cem001f, lat001):
        """[CP-793]"""
        reserva = reservar(
            1,
            base,
            en_noviembre(3, 10),
            "Pendiente",
            [(tor001, verano, d("2")), (cem001f, None, d("2.5")), (lat001, None, d("6"))],
        )
        antes = en_la_base(reserva)
        items_antes = items(reserva)
        productos = (tor001, cem001f, lat001)

        assert [producto_en_reserva_pendiente(p) for p in productos] == [True, True, True]

        reserva.cancelar()

        assert en_la_base(reserva) == antes[:3] + ("Anulada",) + antes[4:]
        assert antes[1:3] == (base.pk, en_noviembre(3, 10))
        assert antes[4:] == (d("2016.00"), d("89.60"), d("1926.40"))
        assert items(reserva) == items_antes
        assert len(items_antes) == 3
        assert (stock(tor001), stock(cem001f), stock(lat001)) == (40, 50, 16)
        assert lotes(lat001) == [(6, date(2026, 11, 30)), (10, date(2026, 12, 6))]
        assert [producto_en_reserva_pendiente(p) for p in productos] == [False, False, False]

    @pytest.mark.parametrize(
        "estado, mensaje",
        [("Anulada", YA_ANULADA), ("Confirmada", YA_CONFIRMADA)],
    )
    def test_una_reserva_anulada_o_confirmada_no_se_cancela(
        self, base, tor001, verano, estado, mensaje
    ):
        """[CP-794] pasos 1, 2 y 4"""
        reserva = pendiente(base, tor001, verano, estado=estado)
        antes = en_la_base(reserva)
        items_antes = items(reserva)

        error = rechazo(reserva)

        assert error.messages == [mensaje]
        assert en_la_base(reserva) == antes
        assert antes[3] == estado
        assert items(reserva) == items_antes
        assert datos(reserva) == en_la_base(reserva)

    def test_una_reserva_cancelada_no_se_cancela_de_nuevo(self, base, tor001, verano):
        """[CP-794] pasos 3 y 4"""
        reserva = pendiente(base, tor001, verano)
        reserva.cancelar()
        items_antes = items(reserva)

        error = rechazo(reserva)

        assert error.messages == [YA_ANULADA]
        assert en_la_base(reserva)[3] == "Anulada"
        assert items(reserva) == items_antes
        assert datos(reserva) == en_la_base(reserva)

    @pytest.mark.django_db(transaction=True)
    def test_dos_cancelaciones_simultaneas(self, base, tor001, verano):
        """[CP-795]"""
        reserva = pendiente(base, tor001, verano)
        otra = Reserva.objects.get(pk=reserva.pk)

        with transaction.atomic():
            reserva.cancelar()
            hilo, segunda = en_otra_conexion(otra.cancelar)
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].messages == [YA_ANULADA]
        assert en_la_base(reserva)[3] == "Anulada"

    def test_cancelar_con_una_reserva_leida_antes(self, base, tor001, verano):
        """[CP-796] paso 1 y 3"""
        reserva = pendiente(base, tor001, verano)
        primera = Reserva.objects.get(pk=reserva.pk)
        Reserva.objects.get(pk=reserva.pk).cancelar()

        error = rechazo(primera)

        assert error.messages == [YA_ANULADA]
        assert primera.estado == "Anulada"
        assert datos(primera) == en_la_base(reserva)

    def test_cancelar_con_una_reserva_leida_antes_de_confirmarse(self, base, tor001, verano):
        """[CP-796] pasos 2 y 3"""
        reserva = pendiente(base, tor001, verano, numero=2)
        leida = Reserva.objects.get(pk=reserva.pk)
        Reserva.objects.filter(pk=reserva.pk).update(estado="Confirmada")

        error = rechazo(leida)

        assert error.messages == [YA_CONFIRMADA]
        assert leida.estado == "Confirmada"
        assert datos(leida) == en_la_base(reserva)
        assert en_la_base(reserva)[3] == "Confirmada"
