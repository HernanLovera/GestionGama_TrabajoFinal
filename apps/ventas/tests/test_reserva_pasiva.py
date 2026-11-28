"""
Pruebas de la reserva pasiva (las unidades reservadas en la venta común) —
Gestión Gama.

Pruebas de integración de la venta común con las reservas pendientes: lo que
se puede vender (en la pantalla, al registrar y en la orden de Mercado Pago),
el mensaje que nombra lo reservado, la cancelación de las reservas vencidas al
armar la venta, el reparto del descuento por expiración y el descuento de los
lotes, que respetan lo reservado.

Fuentes: CU-76 (excepción 4), CU-126 y las decisiones del autor D-936 a D-938
(docs/Ventas/pruebas/PRUEBAS_ventas_modelos.md), D-939 (en el documento de
descuentos) y D-940 (en el de inventario), con D-928 a D-935.

Los datos son los de la sección 20 de ventas (las reservas del 10/11 a las
09:00) y salen de las pruebas de la cancelación automática.
"""

import html
import re
from datetime import date
from decimal import Decimal

import pytest
from django.core import mail
from django.core.exceptions import ValidationError
from django.urls import reverse
from freezegun import freeze_time

from apps.clientes.models import Cliente, EnlaceReserva
from apps.clientes.tests.conftest import guardar_enlace
from apps.clientes.tests.test_reserva_cliente import dice, filas
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.descuentos.servicios import repartir_en_descuentos
from apps.inventario.models import ProductoEmpaquetado
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.models import OrdenPago, Reserva, Venta

from .test_cancelacion_automatica import (  # noqa: F401 (fixtures)
    anuncios,
    cancelaciones,
    datos,
    datos_paquete,
    en_hora,
    estados,
    guardar_reserva,
    pasarela,
    sin_avisos,
)

DIEZ = en_hora(2026, 11, 10, 10)


def armar(codigo, cantidad):
    """Arma una venta con esa cantidad del producto; devuelve la venta y sus items."""
    return Venta.armar([(codigo, Decimal(cantidad))])


def rechazo(codigo, cantidad):
    """El mensaje con el que se rechaza armar la venta, en el código del producto."""
    with pytest.raises(ValidationError) as error:
        armar(codigo, cantidad)
    return error.value.message_dict[codigo]


def stock(producto):
    producto.refresh_from_db()
    return producto.cant_stock


def lotes(producto):
    return dict(producto.lotes.values_list("fecha_expiracion", "cant_unidades"))


# ############################################################################
# 26. LA VENTA COMÚN CON UNIDADES RESERVADAS — CU-76, D-936 a D-938
# ############################################################################


@pytest.mark.django_db
class TestLaVentaConUnidadesReservadas:
    def test_vender_lo_que_no_esta_reservado(self, datos):
        """[CP-1669]"""
        with freeze_time(DIEZ):
            _, items = armar("TOR001", "28")
            assert [item.cantidad for item in items] == [Decimal("28")]
            assert rechazo("TOR001", "29") == [
                "No hay stock suficiente: hay 28 disponibles para vender y 2 en reserva."
            ]

            Reserva.objects.get(pk=datos.primera.pk).cancelar()
            _, items = armar("TOR001", "30")
            assert [item.cantidad for item in items] == [Decimal("30")]
            assert rechazo("TOR001", "31") == ["No hay stock suficiente: hay 30."]
        assert stock(datos.tornillos) == Decimal("30")

    def test_lo_reservado_por_varias_reservas(self, datos):
        """[CP-1670]"""
        with freeze_time(DIEZ):
            _, items = armar("LAT004", "43")
            assert sum(item.cantidad for item in items) == Decimal("43")
            assert rechazo("LAT004", "44") == [
                "No hay stock suficiente: hay 43 disponibles para vender y 17 en reserva."
            ]

    def test_lo_reservado_de_un_producto_por_peso(self, datos, datos_paquete):
        """[CP-1671]"""
        with freeze_time(DIEZ), sin_avisos():
            bolsa = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Bolsa de cemento 25 kg",
                    cod_producto="CEM001",
                    tipo_medicion="Peso",
                    cant_paquete=Decimal("25"),
                    es_fraccionable=True,
                    cod_fraccionable="CEM001F",
                    cant_stock=Decimal("12"),
                )
            )
            _, suelto, _ = bolsa.fraccionar(2)
            assert suelto.cant_stock == Decimal("50")
            obra = DescPorPlazo.crear([suelto], "Obra", 10, 1, 11, 30, 11)
            guardar_reserva(4, datos.carlos, [(suelto, obra, "2.5", None)])

            _, items = armar("CEM001F", "47.5")
            assert sum(item.cantidad for item in items) == Decimal("47.5")
            assert rechazo("CEM001F", "48") == [
                "No hay stock suficiente: hay 47,5 kg disponibles para vender y 2,5 kg en reserva."
            ]

    def test_registrar_la_venta_respeta_lo_reservado(self, datos):
        """[CP-1672]"""
        with freeze_time(DIEZ):
            _, items = armar("TOR001", "28")
            guardar_reserva(4, datos.carlos, [(datos.tornillos, datos.verano, "1", None)])

            with pytest.raises(ValidationError) as error:
                Venta.registrar(datos.cajero, items, "Efectivo", None)

        assert error.value.message_dict["TOR001"] == [
            "No hay stock suficiente: hay 27 disponibles para vender y 3 en reserva."
        ]
        assert not Venta.objects.exists()
        assert stock(datos.tornillos) == Decimal("30")

    def test_la_orden_de_mercado_pago_respeta_lo_reservado(self, datos, pasarela):
        """[CP-1673]"""
        with freeze_time(DIEZ):
            with pytest.raises(ValidationError) as error:
                OrdenPago.crear(datos.cajero, [("TOR001", Decimal("29"))], None)
            assert error.value.message_dict["TOR001"] == [
                "No hay stock suficiente: hay 28 disponibles para vender y 2 en reserva."
            ]
            assert not OrdenPago.objects.exists()

            OrdenPago.crear(datos.cajero, [("TOR001", Decimal("28"))], None)
            # Las 28 quedan en cobro sin salir del stock.
            assert stock(datos.tornillos) == Decimal("30")

            assert rechazo("TOR001", "1") == [
                "No hay stock suficiente: hay 0 disponibles para vender, 2 en reserva y "
                "28 en un cobro pendiente."
            ]

    def test_armar_la_venta_cancela_las_reservas_vencidas(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1674]"""
        with freeze_time(en_hora(2026, 11, 12, 8, 59)):
            assert rechazo("TOR001", "30") == [
                "No hay stock suficiente: hay 28 disponibles para vender y 2 en reserva."
            ]
        assert set(estados().values()) == {"Pendiente"}

        with (
            freeze_time(en_hora(2026, 11, 12, 9)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            _, items = armar("TOR001", "30")
        assert [item.cantidad for item in items] == [Decimal("30")]
        assert set(estados().values()) == {"Anulada"}
        assert [a["detalle"] for a in cancelaciones(anuncios)] == [
            "RVA-00000001 (pasaron 48 horas)",
            "RVA-00000002 (pasaron 48 horas)",
            "RVA-00000003 (pasaron 48 horas)",
        ]
        assert len(mail.outbox) == 3

    def test_la_venta_no_toca_los_lotes_reservados(self, datos):
        """[CP-1675]"""
        with freeze_time(DIEZ):
            _, items = armar("LAT004", "20")
            venta = Venta.registrar(datos.cajero, items, "Efectivo", None)

        assert [(item.descuento_id, item.cantidad) for item in venta.items.order_by("pk")] == [
            (datos.vencimiento.pk, Decimal("13")),
            (None, Decimal("7")),
        ]
        assert stock(datos.latex) == Decimal("40")
        assert lotes(datos.latex) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("7"),
            date(2026, 12, 30): Decimal("23"),
        }
        assert set(estados().values()) == {"Pendiente"}

        with freeze_time(en_hora(2026, 11, 10, 10, 5)):
            Reserva.objects.get(pk=datos.segunda.pk).confirmar(datos.cajero, "Efectivo")
            Reserva.objects.get(pk=datos.tercera.pk).confirmar(datos.cajero, "Efectivo")
        assert estados()["RVA-00000002"] == "Confirmada"
        assert estados()["RVA-00000003"] == "Confirmada"
        assert lotes(datos.latex) == {date(2026, 12, 30): Decimal("23")}

    def test_lo_reservado_de_un_empaquetado_por_peso(self, datos, datos_paquete):
        """[CP-1678]"""
        with freeze_time(DIEZ), sin_avisos():
            bolsa = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Bolsa de cemento 25 kg",
                    cod_producto="CEM001",
                    tipo_medicion="Peso",
                    cant_paquete=Decimal("25"),
                    cant_stock=Decimal("12"),
                )
            )
            obra = DescPorPlazo.crear([bolsa], "Obra", 10, 1, 11, 30, 11)
            guardar_reserva(4, datos.carlos, [(bolsa, obra, "2", None)])

            _, items = armar("CEM001", "10")
            assert sum(item.cantidad for item in items) == Decimal("10")
            assert rechazo("CEM001", "11") == [
                "No hay stock suficiente: hay 10 disponibles para vender y 2 en reserva."
            ]


# ############################################################################
# 33 (DESCUENTOS). EL REPARTO CON LOS LOTES RESERVADOS — D-333, D-939
# ############################################################################


@pytest.mark.django_db
class TestElRepartoConLosLotesReservados:
    def test_el_reparto_con_los_lotes_reservados(self, datos):
        """[CP-1676]"""
        with freeze_time(DIEZ):
            partes = repartir_en_descuentos(datos.latex, Decimal("20"), date(2026, 11, 10))
            assert [(d.pk if d else None, c) for d, c in partes] == [
                (datos.vencimiento.pk, Decimal("13")),
                (None, Decimal("7")),
            ]

            Reserva.objects.get(pk=datos.segunda.pk).cancelar()
            Reserva.objects.get(pk=datos.tercera.pk).cancelar()
            partes = repartir_en_descuentos(datos.latex, Decimal("20"), date(2026, 11, 10))
            assert [(d.pk if d else None, c) for d, c in partes] == [
                (datos.vencimiento.pk, Decimal("20")),
            ]


def bajar_el_lote_del_12(datos):
    """El lote del 12/11 de LAT004 baja a 8: queda por debajo de sus 10 unidades reservadas."""
    with sin_avisos():
        datos.vencimiento.producto.cargar_lotes(
            [
                (Decimal("8"), date(2026, 11, 12)),
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("32"), date(2026, 12, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
    assert set(estados().values()) == {"Pendiente"}


@pytest.mark.django_db
class TestUnLotePorDebajoDeLoReservado:
    def test_el_reparto_con_un_lote_por_debajo_de_lo_reservado(self, datos):
        """[CP-1679]"""
        with freeze_time(DIEZ):
            bajar_el_lote_del_12(datos)
            partes = repartir_en_descuentos(datos.latex, Decimal("20"), date(2026, 11, 10))
        assert [(d.pk if d else None, c) for d, c in partes] == [
            (datos.vencimiento.pk, Decimal("13")),
            (None, Decimal("7")),
        ]

    def test_descontar_con_un_lote_por_debajo_de_lo_reservado(self, datos):
        """[CP-1680]"""
        with freeze_time(DIEZ):
            bajar_el_lote_del_12(datos)
            datos.latex.descontar_lotes(Decimal("5"))
        assert lotes(datos.latex) == {
            date(2026, 11, 12): Decimal("8"),
            date(2026, 11, 15): Decimal("15"),
            date(2026, 12, 30): Decimal("32"),
        }


# ############################################################################
# 29 (INVENTARIO). LOS LOTES RESERVADOS — D-940
# ############################################################################


@pytest.fixture
def pegamento(datos_paquete):
    """Carlos Benítez y PEG001 (20 unidades en 4 lotes de 5), con Vencimiento pegamento y Obra."""

    class Datos:
        pass

    d = Datos()
    d.carlos = Cliente.crear(
        "Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100"
    )
    d.pegamento = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Pegamento",
            cod_producto="PEG001",
            es_expirable=True,
            cant_stock=Decimal("20"),
        )
    )
    with sin_avisos():
        d.pegamento.cargar_lotes(
            [
                (Decimal("5"), date(2026, 11, 13)),
                (Decimal("5"), date(2026, 11, 14)),
                (Decimal("5"), date(2026, 11, 20)),
                (Decimal("5"), date(2026, 11, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
        d.vencimiento = DescPorExpiracion.crear("Vencimiento pegamento", 10, 10, d.pegamento)
        d.obra = DescPorPlazo.crear([d.pegamento], "Obra", 10, 1, 11, 30, 11)
    return d


@pytest.mark.django_db
class TestLosLotesReservados:
    def test_descontar_los_lotes_salteando_lo_reservado(self, pegamento):
        """[CP-1677]"""
        guardar_reserva(
            1,
            pegamento.carlos,
            [
                (pegamento.pegamento, pegamento.vencimiento, "5", date(2026, 11, 13)),
                (pegamento.pegamento, pegamento.vencimiento, "1", date(2026, 11, 14)),
            ],
        )

        with freeze_time(DIEZ):
            pegamento.pegamento.descontar_lotes(Decimal("4"))
        assert lotes(pegamento.pegamento) == {
            date(2026, 11, 13): Decimal("5"),
            date(2026, 11, 14): Decimal("1"),
            date(2026, 11, 20): Decimal("5"),
            date(2026, 11, 30): Decimal("5"),
        }

        with freeze_time(DIEZ):
            pegamento.pegamento.descontar_lotes(Decimal("6"))
        assert lotes(pegamento.pegamento) == {
            date(2026, 11, 13): Decimal("5"),
            date(2026, 11, 14): Decimal("1"),
            date(2026, 11, 30): Decimal("4"),
        }

    def test_una_reserva_por_plazo_no_ocupa_lotes(self, pegamento):
        """[CP-1677] paso 3"""
        guardar_reserva(1, pegamento.carlos, [(pegamento.pegamento, pegamento.obra, "6", None)])

        with freeze_time(DIEZ):
            pegamento.pegamento.descontar_lotes(Decimal("4"))
        assert lotes(pegamento.pegamento) == {
            date(2026, 11, 13): Decimal("1"),
            date(2026, 11, 14): Decimal("5"),
            date(2026, 11, 20): Decimal("5"),
            date(2026, 11, 30): Decimal("5"),
        }


# ############################################################################
# 30 (INVENTARIO) Y 28 (PANTALLAS DE INVENTARIO). FRACCIONAR CON PAQUETES
# RESERVADOS — D-941, D-942
# ############################################################################

SUPERA = "La cantidad a fraccionar supera el stock disponible."


def cemento_reservado(datos_paquete, bolsas):
    """
    Carlos Benítez, el gerente, CEM001 (12 bolsas, fraccionable) con el plazo
    Obra y la reserva pendiente RVA-00000004 de esas bolsas.
    """

    class Datos:
        pass

    d = Datos()
    d.carlos = Cliente.crear(
        "Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100"
    )
    d.gerente = crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")
    with sin_avisos():
        d.bolsa = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                cant_paquete=Decimal("25"),
                es_fraccionable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("12"),
                umbral_minimo=5,
            )
        )
        d.obra = DescPorPlazo.crear([d.bolsa], "Obra", 10, 1, 11, 30, 11)
    d.reserva = guardar_reserva(4, d.carlos, [(d.bolsa, d.obra, str(bolsas), None)])
    return d


def fraccionar(bolsa, cantidad):
    return ProductoEmpaquetado.objects.get(pk=bolsa.pk).fraccionar(cantidad)


def visible(respuesta):
    """El texto que lee el usuario, sin etiquetas ni espacios de más."""
    assert respuesta.status_code == 200
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).replace(" .", ".").replace(" )", ")")


def ventana(client, bolsa):
    return client.get(
        reverse("inventario:fraccionar_producto", args=[bolsa.pk]), HTTP_HX_REQUEST="true"
    )


def guardar(client, bolsa, cantidad):
    return client.post(
        reverse("inventario:confirmar_fraccionar", args=[bolsa.pk]),
        {"cantidad_a_fraccionar": cantidad},
        HTTP_HX_REQUEST="true",
    )


@pytest.mark.django_db
class TestFraccionarConPaquetesReservados:
    def test_fraccionar_solo_lo_no_reservado(self, datos_paquete):
        """[CP-1681]"""
        d = cemento_reservado(datos_paquete, 2)
        with freeze_time(DIEZ):
            _, suelto, _ = fraccionar(d.bolsa, 10)
        assert stock(d.bolsa) == Decimal("2")
        assert stock(suelto) == Decimal("250")
        assert set(estados().values()) == {"Pendiente"}

    def test_fraccionar_mas_de_lo_no_reservado(self, datos_paquete):
        """[CP-1681] paso 2"""
        d = cemento_reservado(datos_paquete, 2)
        suelto = d.bolsa.producto_fraccionado
        with freeze_time(DIEZ), pytest.raises(ValidationError) as error:
            fraccionar(d.bolsa, 11)
        assert error.value.message_dict == {"cantidad_a_fraccionar": [SUPERA]}
        assert stock(d.bolsa) == Decimal("12")
        assert stock(suelto) == Decimal("0")

    def test_fraccionar_cancela_antes_las_reservas_vencidas(
        self, datos_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1682]"""
        d = cemento_reservado(datos_paquete, 2)
        with (
            freeze_time(en_hora(2026, 11, 12, 9)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            fraccionar(d.bolsa, 12)
        assert stock(d.bolsa) == Decimal("0")
        assert estados()["RVA-00000004"] == "Anulada"
        assert [a["detalle"] for a in cancelaciones(anuncios)] == [
            "RVA-00000004 (pasaron 48 horas)"
        ]
        assert len(mail.outbox) == 1


@pytest.mark.django_db
class TestLaVentanaDelFraccionamientoConPaquetesReservados:
    def test_el_recuadro_con_los_paquetes_reservados(self, client, datos_paquete):
        """[CP-1683]"""
        d = cemento_reservado(datos_paquete, 2)
        client.force_login(d.gerente)
        with freeze_time(DIEZ):
            assert "posee 10 paquetes disponibles para fraccionar (2 en reserva)." in visible(
                ventana(client, d.bolsa)
            )

            Reserva.objects.get(pk=d.reserva.pk).cancelar()
            contenido = visible(ventana(client, d.bolsa))
            assert "posee 12 paquetes disponibles para fraccionar." in contenido
            assert "en reserva" not in contenido

            # Paso 3 (agregado por la mutación 37 de ventas, respuesta 332).
            guardar_reserva(5, d.carlos, [(d.bolsa, d.obra, "11", None)])
            assert "posee 1 paquete disponible para fraccionar (11 en reserva)." in visible(
                ventana(client, d.bolsa)
            )

    @pytest.mark.parametrize(
        "bolsas, cantidad, mensaje",
        [
            (2, "11", SUPERA + " (Hay 10 paquetes disponibles y 2 en reserva)."),
            (11, "2", SUPERA + " (Hay 1 paquete disponible y 11 en reserva)."),
        ],
        ids=["plural", "singular"],
    )
    def test_el_error_de_la_cantidad_con_paquetes_reservados(
        self, client, datos_paquete, bolsas, cantidad, mensaje
    ):
        """[CP-1684]"""
        d = cemento_reservado(datos_paquete, bolsas)
        client.force_login(d.gerente)
        with freeze_time(DIEZ):
            respuesta = guardar(client, d.bolsa, cantidad)
        assert respuesta.context["form"].errors["cantidad_a_fraccionar"] == [mensaje]
        assert "¿Está seguro" not in visible(respuesta)
        assert stock(d.bolsa) == Decimal("12")

    def test_todos_los_paquetes_reservados(self, client, datos_paquete):
        """[CP-1685]"""
        d = cemento_reservado(datos_paquete, 12)
        client.force_login(d.gerente)
        with freeze_time(DIEZ):
            respuesta = ventana(client, d.bolsa)
        assert "No hay paquetes disponibles para fraccionar (12 en reserva)." in visible(respuesta)
        assert "form" not in respuesta.context or respuesta.context.get("form") is None


# ############################################################################
# 15 (CLIENTES) Y 20 (PANTALLAS DE CLIENTES). EL ENLACE CON UNIDADES
# RESERVADAS — D-943, D-944
# ############################################################################

CODIGO_OBRA = "codigo-de-prueba-del-enlace-de-obra"
CODIGO_LATEX = "codigo-de-prueba-del-enlace-de-latex"
VENCIDA = "La reserva RVA-0000000{} se canceló: pasaron 48 horas desde que se hizo."


def oferta(codigo):
    """Lo que ofrece el enlace: {código: (disponible, lotes)}."""
    _, _, filas_oferta = EnlaceReserva.abrir(codigo)
    return {
        fila["producto"].cod_producto: (fila["disponible"], fila["lotes"]) for fila in filas_oferta
    }


def reservar_con(codigo, cod_producto, cantidad):
    """Reserva con el enlace, con lo que la página mostró."""
    _, _, filas_oferta = EnlaceReserva.abrir(codigo)
    mostrados = {
        fila["producto"].cod_producto: (fila["producto"].precio_venta, fila["porcentaje"])
        for fila in filas_oferta
    }
    return EnlaceReserva.reservar(codigo, {cod_producto: Decimal(cantidad)}, mostrados)


def items(reserva):
    return list(
        reserva.items.order_by("pk").values_list(
            "cod_producto", "cantidad", "fecha_expiracion_lote"
        )
    )


def obra_con_enlace(datos_paquete, bolsas):
    """CEM001 con Obra, la reserva RVA-00000004 de esas bolsas y el enlace de Carlos para Obra."""
    d = cemento_reservado(datos_paquete, bolsas)
    guardar_enlace(d.carlos, d.obra, CODIGO_OBRA, en_hora(2026, 11, 10, 9))
    return d


def latex_con_enlace(datos_paquete, pinturas=False):
    """
    Carlos Benítez y LAT004 (stock 60) con Vencimiento latex (25 %, 10 días),
    lotes de 10 (12/11/2026), 20 (15/11/2026) y 30 (30/12/2026), el enlace de
    Carlos para Vencimiento latex y, si se pide, el plazo Pinturas.
    """

    class Datos:
        pass

    d = Datos()
    d.carlos = Cliente.crear(
        "Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100"
    )
    with sin_avisos():
        d.latex = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Latex interior 4 L",
                cod_producto="LAT004",
                es_expirable=True,
                cant_stock=Decimal("60"),
            )
        )
        d.vencimiento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, d.latex)
        d.latex.cargar_lotes(
            [
                (Decimal("10"), date(2026, 11, 12)),
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("30"), date(2026, 12, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
        if pinturas:
            d.pinturas = DescPorPlazo.crear([d.latex], "Pinturas", 10, 1, 11, 30, 11)
    guardar_enlace(d.carlos, d.vencimiento, CODIGO_LATEX, en_hora(2026, 11, 10, 9))
    return d


@pytest.mark.django_db
class TestElEnlaceConUnidadesReservadas:
    def test_lo_disponible_en_un_plazo(self, datos_paquete):
        """[CP-1686]"""
        d = obra_con_enlace(datos_paquete, 2)
        with freeze_time(DIEZ):
            assert oferta(CODIGO_OBRA) == {"CEM001": (Decimal("10"), [])}

            with pytest.raises(ValidationError) as error:
                reservar_con(CODIGO_OBRA, "CEM001", "11")
            assert error.value.message_dict == {
                "cantidad_CEM001": ["No hay unidades suficientes: hay 10."]
            }
            assert estados() == {"RVA-00000004": "Pendiente"}

            reserva = reservar_con(CODIGO_OBRA, "CEM001", "10")
        assert reserva.cod_reserva == "RVA-00000005"
        assert items(reserva) == [("CEM001", Decimal("10"), None)]
        assert estados() == {"RVA-00000004": "Pendiente", "RVA-00000005": "Pendiente"}
        assert stock(d.bolsa) == Decimal("12")

    def test_todas_las_unidades_reservadas(self, datos_paquete):
        """[CP-1687]"""
        obra_con_enlace(datos_paquete, 12)
        with freeze_time(DIEZ), pytest.raises(ValidationError) as error:
            EnlaceReserva.abrir(CODIGO_OBRA)
        assert error.value.messages == ["La promoción ya no está disponible."]

    def test_lo_disponible_en_una_expiracion_por_lote(self, datos_paquete):
        """[CP-1688]"""
        d = latex_con_enlace(datos_paquete)
        guardar_reserva(4, d.carlos, [(d.latex, d.vencimiento, "10", date(2026, 11, 12))])
        with freeze_time(DIEZ):
            assert oferta(CODIGO_LATEX) == {
                "LAT004": (Decimal("20"), [(date(2026, 11, 15), Decimal("20"))])
            }
            reserva = reservar_con(CODIGO_LATEX, "LAT004", "20")
        assert items(reserva) == [("LAT004", Decimal("20"), date(2026, 11, 15))]

    def test_el_tope_del_stock_en_una_expiracion(self, datos_paquete):
        """[CP-1689]"""
        d = latex_con_enlace(datos_paquete, pinturas=True)
        guardar_reserva(4, d.carlos, [(d.latex, d.pinturas, "45", None)])
        with freeze_time(DIEZ):
            assert oferta(CODIGO_LATEX) == {
                "LAT004": (
                    Decimal("15"),
                    [(date(2026, 11, 12), Decimal("10")), (date(2026, 11, 15), Decimal("20"))],
                )
            }
            with pytest.raises(ValidationError) as error:
                reservar_con(CODIGO_LATEX, "LAT004", "16")
            assert error.value.message_dict == {
                "cantidad_LAT004": ["No hay unidades suficientes: hay 15."]
            }

            reserva = reservar_con(CODIGO_LATEX, "LAT004", "15")
        assert items(reserva) == [
            ("LAT004", Decimal("10"), date(2026, 11, 12)),
            ("LAT004", Decimal("5"), date(2026, 11, 15)),
        ]

    def test_reservar_cancela_antes_las_reservas_vencidas(
        self, datos_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1690]"""
        d = obra_con_enlace(datos_paquete, 2)
        Reserva.objects.filter(pk=d.reserva.pk).update(fecha_hora_reservado=en_hora(2026, 11, 8, 9))
        with freeze_time(DIEZ):
            assert oferta(CODIGO_OBRA) == {"CEM001": (Decimal("12"), [])}
            with django_capture_on_commit_callbacks(execute=True):
                reserva = reservar_con(CODIGO_OBRA, "CEM001", "12")
        assert items(reserva) == [("CEM001", Decimal("12"), None)]
        assert estados() == {"RVA-00000004": "Anulada", "RVA-00000005": "Pendiente"}
        assert [a["detalle"] for a in cancelaciones(anuncios)] == [
            "RVA-00000004 (pasaron 48 horas)"
        ]
        assert len(mail.outbox) == 1
        assert "pasaron 48 horas" in mail.outbox[0].body

    def test_reservar_vence_antes_los_cobros_pasados_de_plazo(
        self, datos_paquete, anuncios, pasarela, django_capture_on_commit_callbacks
    ):
        """[CP-1697] (agregado por la mutación 38 de ventas, respuesta 352)"""
        d = obra_con_enlace(datos_paquete, 2)
        Reserva.objects.filter(pk=d.reserva.pk).update(fecha_hora_reservado=en_hora(2026, 11, 8, 9))
        with freeze_time(en_hora(2026, 11, 10, 8, 58)):
            orden = OrdenPago.crear_de_reserva(d.gerente, Reserva.objects.get(pk=d.reserva.pk))
        # La orden de una reserva no aparta nada aparte: el stock no cambia.
        assert stock(d.bolsa) == Decimal("12")

        with freeze_time(DIEZ), django_capture_on_commit_callbacks(execute=True):
            reserva = reservar_con(CODIGO_OBRA, "CEM001", "12")
        orden.refresh_from_db()
        assert orden.estado == OrdenPago.Estado.VENCIDA
        assert stock(d.bolsa) == Decimal("12")
        assert items(reserva) == [("CEM001", Decimal("12"), None)]
        assert estados() == {"RVA-00000004": "Anulada", "RVA-00000005": "Pendiente"}
        assert [a["detalle"] for a in cancelaciones(anuncios)] == [
            "RVA-00000004 (pasaron 48 horas)"
        ]
        assert len(mail.outbox) == 1


@pytest.mark.django_db
class TestLaPaginaDelEnlaceConUnidadesReservadas:
    def test_el_encabezado_y_lo_disponible(self, client, datos_paquete):
        """[CP-1691]"""
        d = latex_con_enlace(datos_paquete, pinturas=True)
        guardar_reserva(4, d.carlos, [(d.latex, d.vencimiento, "5", date(2026, 11, 12))])
        guardar_reserva(5, d.carlos, [(d.latex, d.pinturas, "40", None)])
        with freeze_time(DIEZ):
            respuesta = client.get(reverse("clientes:reservar", args=[CODIGO_LATEX]))
        assert dice(
            respuesta,
            "5 unidades de este producto vencerán el 12/11 "
            "20 unidades de este producto vencerán el 15/11",
        )
        assert [fila[:5] for fila in filas(respuesta)] == [
            ["Latex interior 4 L", "$2.240,00", "25 %", "$1.680,00", "15"]
        ]


# ############################################################################
# 27 (VENTAS) Y 19 (PANTALLAS DE VENTAS). LA RESERVA VENCIDA AL CONFIRMARLA O
# CANCELARLA, Y EN LA PESTAÑA — D-945, D-946
# ############################################################################


def vencida_el_8(datos_paquete, minuto=0):
    """CEM001 con Obra y la reserva RVA-00000004 de 2 bolsas, del 08/11/2026 a las 09:00."""
    d = cemento_reservado(datos_paquete, 2)
    Reserva.objects.filter(pk=d.reserva.pk).update(
        fecha_hora_reservado=en_hora(2026, 11, 8, 9, minuto)
    )
    return d


def reserva(d):
    return Reserva.objects.get(pk=d.reserva.pk)


@pytest.mark.django_db
class TestLaReservaVencidaAlConfirmarlaOCancelarla:
    def test_confirmar_una_reserva_vencida(
        self, datos_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1692]"""
        d = vencida_el_8(datos_paquete)
        with freeze_time(en_hora(2026, 11, 10, 8, 59)):
            reserva(d).controlar_confirmacion()
        assert estados() == {"RVA-00000004": "Pendiente"}

        with freeze_time(en_hora(2026, 11, 10, 9)):
            with (
                django_capture_on_commit_callbacks(execute=True),
                pytest.raises(ValidationError) as error,
            ):
                reserva(d).controlar_confirmacion()
            assert error.value.messages == [VENCIDA.format(4)]
            assert estados() == {"RVA-00000004": "Anulada"}
            assert [a["detalle"] for a in cancelaciones(anuncios)] == [
                "RVA-00000004 (pasaron 48 horas)"
            ]
            assert len(mail.outbox) == 1
            assert "pasaron 48 horas" in mail.outbox[0].body

            with (
                django_capture_on_commit_callbacks(execute=True),
                pytest.raises(ValidationError) as error,
            ):
                reserva(d).controlar_confirmacion()
        assert error.value.messages == ["La reserva ya está anulada."]
        assert len(cancelaciones(anuncios)) == 1
        assert len(mail.outbox) == 1

    def test_cancelar_una_reserva_vencida(
        self, datos_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1693]"""
        d = vencida_el_8(datos_paquete)
        with freeze_time(DIEZ), django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ValidationError) as error:
                reserva(d).cancelar()
        assert error.value.messages == [VENCIDA.format(4)]
        assert estados() == {"RVA-00000004": "Anulada"}
        assert [a["operacion"] for a in anuncios] == ["Cancelación automática de reserva"]
        assert len(mail.outbox) == 1
        assert "pasaron 48 horas" in mail.outbox[0].body

    def test_una_reserva_vencida_con_un_cobro_en_curso(
        self, datos_paquete, anuncios, pasarela, django_capture_on_commit_callbacks
    ):
        """[CP-1694]"""
        d = vencida_el_8(datos_paquete)
        with freeze_time(en_hora(2026, 11, 10, 8, 58)):
            OrdenPago.crear_de_reserva(d.gerente, reserva(d))
        with (
            freeze_time(en_hora(2026, 11, 10, 9, 1)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            with pytest.raises(ValidationError) as error:
                reserva(d).controlar_confirmacion()
        assert error.value.messages == ["La reserva tiene un cobro con Mercado Pago en curso."]
        assert estados() == {"RVA-00000004": "Pendiente"}
        assert cancelaciones(anuncios) == []
        assert mail.outbox == []


@pytest.mark.django_db
class TestLasReservasVencidasEnLaPestana:
    def test_la_pestana_cancela_las_reservas_vencidas(
        self, client, datos_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1695]"""
        d = vencida_el_8(datos_paquete)
        guardar_reserva(5, d.carlos, [(d.bolsa, d.obra, "2", None)])
        client.force_login(d.gerente)
        with freeze_time(DIEZ), django_capture_on_commit_callbacks(execute=True):
            respuesta = client.get(reverse("ventas:ventas"), {"pestana": "reservas"})
        assert respuesta.status_code == 200
        lista = {r.cod_reserva: r.estado for r in respuesta.context["pagina"]}
        assert lista == {"RVA-00000004": "Anulada", "RVA-00000005": "Pendiente"}
        assert [a["detalle"] for a in cancelaciones(anuncios)] == [
            "RVA-00000004 (pasaron 48 horas)"
        ]
        assert len(mail.outbox) == 1

    def test_confirmar_o_cancelar_una_reserva_que_vencio_con_la_pestana_abierta(
        self, client, datos_paquete, django_capture_on_commit_callbacks
    ):
        """[CP-1696]"""
        d = vencida_el_8(datos_paquete)
        otra = guardar_reserva(5, d.carlos, [(d.bolsa, d.obra, "2", None)])
        Reserva.objects.filter(pk=otra.pk).update(fecha_hora_reservado=en_hora(2026, 11, 8, 9, 40))
        client.force_login(d.gerente)
        with freeze_time(en_hora(2026, 11, 10, 8, 30)):
            assert client.get(reverse("ventas:ventas"), {"pestana": "reservas"}).status_code == 200
        assert estados() == {"RVA-00000004": "Pendiente", "RVA-00000005": "Pendiente"}

        with (
            freeze_time(en_hora(2026, 11, 10, 9, 30)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            respuesta = client.get(
                reverse("ventas:confirmar_reserva", args=[d.reserva.pk]), HTTP_HX_REQUEST="true"
            )
        assert VENCIDA.format(4) in visible(respuesta)
        assert estados() == {"RVA-00000004": "Anulada", "RVA-00000005": "Pendiente"}

        with (
            freeze_time(en_hora(2026, 11, 10, 9, 45)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            respuesta = client.get(
                reverse("ventas:cancelar_reserva", args=[otra.pk]), HTTP_HX_REQUEST="true"
            )
        assert VENCIDA.format(5) in visible(respuesta)
        assert estados() == {"RVA-00000004": "Anulada", "RVA-00000005": "Anulada"}
