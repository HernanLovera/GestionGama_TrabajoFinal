"""
Pruebas del alta de la reserva desde el enlace de la promoción (CU-79, CU-113,
RNF-09) — Gestión Gama.

Pruebas de integración del modelo de clientes con los de ventas, descuentos e
inventario: la reserva que registra el enlace, con sus items y sus importes, la
fecha del lote en el item de la reserva y las operaciones simultáneas.

Fuentes: CU-79, CU-113, CO-132, CO-133, RNF-09, el modelo relacional
(ItemReserva, EnlaceReserva) y las decisiones del autor D-479 a D-481 (con
D-430, D-467 y D-472).

Del código existente no se toma nada nuevo: el nombre y los datos de
EnlaceReserva.reservar son los de D-479, y el de la fecha del lote, el de D-480.

Operaciones simultáneas: se ejecutan con dos conexiones a la base; la segunda
corre en otro hilo y se verifica que espere a que termine la primera.
"""

import re
import threading
from datetime import date
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from freezegun import freeze_time

from apps.clientes.models import Cliente, EnlaceReserva
from apps.clientes.tests.conftest import (
    CODIGO_CEMENTO,
    CODIGO_LATEX,
    CODIGO_VERANO,
    en_hora,
    guardar_enlace,
    huella,
    reservar,
    sin_avisos,
)
from apps.descuentos.models import DescPorPlazo
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import ItemReserva, Reserva

FEBRERO = en_hora(2026, 2, 15, 10)
NOVIEMBRE = en_hora(2026, 11, 10, 10)
USADO = "El enlace ya fue utilizado para realizar una reserva."
NO_VALIDO = "El enlace no es válido."
CAMBIARON = "Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla."
CON_FECHA = "Un item con descuento por expiración tiene la fecha del lote."
SIN_FECHA = "Solo un item con descuento por expiración tiene la fecha del lote."

MOSTRADOS_VERANO = {
    "TOR001": (Decimal("2240.00"), 20),
    "TOR002": (Decimal("1050.32"), 20),
}


# ---------------------------------------------------------------------------- ayudas


def items_de(reserva):
    """Los datos de cada item de la reserva, en orden."""
    return [
        (
            item.cod_producto,
            item.nombre_producto,
            item.tipo_producto,
            item.cantidad,
            item.precio_unit,
            item.descuento.nombre_desc if item.descuento else None,
            item.porcentaje_desc,
            item.sub_total,
            item.descuento_monto,
            item.precio_total,
            item.fecha_expiracion_lote,
        )
        for item in reserva.items.order_by("pk")
    ]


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


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


# ############################################################################
# 9. ALTA DE LA RESERVA — CU-79, CO-132, RNF-09, D-479, D-480
# ############################################################################


@pytest.mark.django_db
class TestAltaDeLaReserva:
    @freeze_time(FEBRERO)
    def test_reserva_de_un_descuento_por_plazo(self, verano, carlos):
        """[CP-930]"""
        tornillos = verano.productos.get(cod_producto="TOR001")
        with sin_avisos():
            DescPorPlazo.crear([tornillos], "Herramientas", 30, 1, 2, 28, 2)

        reserva = EnlaceReserva.reservar(
            CODIGO_VERANO,
            {"TOR001": Decimal("2"), "TOR002": Decimal("3")},
            MOSTRADOS_VERANO,
        )

        assert reserva == Reserva.objects.get()
        assert (
            reserva.cod_reserva,
            reserva.cliente,
            reserva.estado,
            reserva.fecha_hora_reservado,
            reserva.subtotal,
            reserva.descuento_total,
            reserva.precio_total,
        ) == (
            "RVA-00000001",
            carlos,
            "Pendiente",
            FEBRERO,
            Decimal("7630.96"),
            Decimal("1526.19"),
            Decimal("6104.77"),
        )
        assert items_de(reserva) == [
            (
                "TOR001",
                "Caja de tornillos 6x40",
                "Empaquetado",
                Decimal("2"),
                Decimal("2240.00"),
                "Verano",
                20,
                Decimal("4480.00"),
                Decimal("896.00"),
                Decimal("3584.00"),
                None,
            ),
            (
                "TOR002",
                "Caja de tornillos 8x60",
                "Empaquetado",
                Decimal("3"),
                Decimal("1050.32"),
                "Verano",
                20,
                Decimal("3150.96"),
                Decimal("630.19"),
                Decimal("2520.77"),
                None,
            ),
        ]
        enlace = EnlaceReserva.objects.get(codigo_enlace=huella(CODIGO_VERANO))
        assert enlace.fecha_hora_uso == FEBRERO
        assert (stock("TOR001"), stock("TOR002")) == (Decimal("30"), Decimal("12"))

    @freeze_time(NOVIEMBRE)
    def test_reserva_de_un_descuento_por_expiracion_separada_por_lote(self, latex, cemento):
        """[CP-931]"""
        reserva = EnlaceReserva.reservar(
            CODIGO_LATEX, {"LAT004": Decimal("25")}, {"LAT004": (Decimal("2240.00"), 25)}
        )

        assert [item[3:] for item in items_de(reserva)] == [
            (
                Decimal("10"),
                Decimal("2240.00"),
                "Vencimiento latex",
                25,
                Decimal("22400.00"),
                Decimal("5600.00"),
                Decimal("16800.00"),
                date(2026, 11, 12),
            ),
            (
                Decimal("15"),
                Decimal("2240.00"),
                "Vencimiento latex",
                25,
                Decimal("33600.00"),
                Decimal("8400.00"),
                Decimal("25200.00"),
                date(2026, 11, 15),
            ),
        ]
        assert (reserva.subtotal, reserva.descuento_total, reserva.precio_total) == (
            Decimal("56000.00"),
            Decimal("14000.00"),
            Decimal("42000.00"),
        )

        reserva = EnlaceReserva.reservar(
            CODIGO_CEMENTO, {"CEM001F": Decimal("20.5")}, {"CEM001F": (Decimal("89.60"), 40)}
        )

        assert items_de(reserva) == [
            (
                "CEM001F",
                "Bolsa de cemento 25 kg - a granel",
                "Fraccionado",
                Decimal("20.5"),
                Decimal("89.60"),
                "Vto cemento suelto",
                40,
                Decimal("1836.80"),
                Decimal("734.72"),
                Decimal("1102.08"),
                date(2026, 11, 12),
            )
        ]

    @pytest.mark.parametrize(
        "descuento, porcentaje, fecha, mensaje",
        [
            ("latex", 25, None, CON_FECHA),
            ("verano", 20, date(2026, 11, 12), SIN_FECHA),
            (None, 0, date(2026, 11, 12), SIN_FECHA),
            ("latex", 25, date(2026, 11, 12), None),
        ],
        ids=["expiracion_sin_fecha", "plazo_con_fecha", "sin_descuento_con_fecha", "valido"],
    )
    def test_la_fecha_del_lote_en_el_item(
        self, request, verano, latex, carlos, descuento, porcentaje, fecha, mensaje
    ):
        """[CP-932]"""
        aplicado = request.getfixturevalue(descuento) if descuento else None
        sub_total = Decimal("2240.00")
        monto = sub_total * porcentaje / 100
        item = ItemReserva(
            reserva=reservar(carlos, 1, "Pendiente"),
            producto=latex.producto,
            descuento=aplicado,
            cantidad=Decimal("1"),
            precio_unit=Decimal("2240.00"),
            porcentaje_desc=porcentaje,
            sub_total=sub_total,
            descuento_monto=monto,
            precio_total=sub_total - monto,
            nombre_producto="Latex interior 4 L",
            cod_producto="LAT004",
            tipo_producto="Empaquetado",
            fecha_expiracion_lote=fecha,
        )

        if mensaje is None:
            item.full_clean()
        else:
            with pytest.raises(ValidationError) as error:
                item.full_clean()
            assert mensaje in error.value.messages

    @freeze_time(FEBRERO)
    @pytest.mark.parametrize(
        "cantidades, mostrados, errores",
        [
            (
                {"TOR001": Decimal("2")},
                {"TOR001": (Decimal("2000.00"), 20)},
                {"__all__": [CAMBIARON]},
            ),
            (
                {"TOR001": Decimal("2")},
                {"TOR001": (Decimal("2240.00"), 25)},
                {"__all__": [CAMBIARON]},
            ),
            (
                {"TOR009": Decimal("1")},
                {"TOR009": (Decimal("100.00"), 20)},
                {"__all__": [CAMBIARON]},
            ),
            (
                {"TOR002": Decimal("13")},
                MOSTRADOS_VERANO,
                {"cantidad_TOR002": ["No hay unidades suficientes: hay 12."]},
            ),
            ({}, MOSTRADOS_VERANO, {"__all__": ["Seleccioná al menos un producto."]}),
        ],
        ids=["precio", "porcentaje", "no_ofrecido", "no_alcanza", "sin_productos"],
    )
    def test_el_alta_rechaza_lo_que_ya_no_es_actual(self, verano, cantidades, mostrados, errores):
        """[CP-935]"""
        with pytest.raises(ValidationError) as error:
            EnlaceReserva.reservar(CODIGO_VERANO, cantidades, mostrados)

        if hasattr(error.value, "error_dict"):
            assert error.value.message_dict == errores
        else:
            assert {"__all__": error.value.messages} == errores
        assert not Reserva.objects.exists()
        enlace = EnlaceReserva.objects.get(codigo_enlace=huella(CODIGO_VERANO))
        assert enlace.fecha_hora_uso is None


# ############################################################################
# 10. OPERACIONES SIMULTÁNEAS DE LA RESERVA — D-430, D-481
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestOperacionesSimultaneas:
    @freeze_time(FEBRERO)
    def test_dos_envios_simultaneos_del_mismo_enlace(self, verano):
        """[CP-933]"""
        with transaction.atomic():
            EnlaceReserva.reservar(CODIGO_VERANO, {"TOR001": Decimal("2")}, MOSTRADOS_VERANO)
            hilo, salida = en_otra_conexion(
                lambda: EnlaceReserva.reservar(
                    CODIGO_VERANO, {"TOR002": Decimal("1")}, MOSTRADOS_VERANO
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [USADO]
        [reserva] = Reserva.objects.all()
        assert [item.cod_producto for item in reserva.items.all()] == ["TOR001"]

    @freeze_time(FEBRERO)
    def test_la_reserva_va_primero_y_la_baja_espera(self, verano, carlos):
        """[CP-934] paso 1"""
        with transaction.atomic():
            EnlaceReserva.reservar(CODIGO_VERANO, {"TOR001": Decimal("2")}, MOSTRADOS_VERANO)
            hilo, salida = en_otra_conexion(lambda: Cliente.objects.get(pk=carlos.pk).dar_baja())
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == ["El cliente tiene reservas pendientes: RVA-00000001."]
        assert Cliente.objects.get(pk=carlos.pk).baja is False

    @freeze_time(FEBRERO)
    def test_la_baja_va_primero_y_la_reserva_espera(self, verano):
        """[CP-934] paso 2"""
        laura = Cliente.crear(
            "Laura", "Fernández", "33210987", "laura.fernandez@correo.com", "3758465522"
        )
        guardar_enlace(laura, verano, "codigo-de-prueba-de-laura", en_hora(2026, 2, 15, 9))

        with transaction.atomic():
            Cliente.objects.get(pk=laura.pk).dar_baja()
            hilo, salida = en_otra_conexion(
                lambda: EnlaceReserva.reservar(
                    "codigo-de-prueba-de-laura", {"TOR001": Decimal("2")}, MOSTRADOS_VERANO
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [NO_VALIDO]
        assert not Reserva.objects.exists()
        enlace = EnlaceReserva.objects.get(codigo_enlace=huella("codigo-de-prueba-de-laura"))
        assert enlace.fecha_hora_uso is None

    @freeze_time(FEBRERO)
    def test_la_reserva_espera_a_otra_operacion_sobre_sus_productos(self, verano):
        """[CP-937]"""
        with transaction.atomic():
            # Otra operación (como una venta en curso) bloquea TOR001 y deja su stock en 1.
            tornillos = Producto.objects.select_for_update().get(cod_producto="TOR001")
            Producto.objects.filter(pk=tornillos.pk).update(cant_stock=Decimal("1"))
            hilo, salida = en_otra_conexion(
                lambda: EnlaceReserva.reservar(
                    CODIGO_VERANO, {"TOR001": Decimal("2")}, MOSTRADOS_VERANO
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].message_dict == {
            "cantidad_TOR001": ["No hay unidades suficientes: hay 1."]
        }
        assert not Reserva.objects.exists()
        enlace = EnlaceReserva.objects.get(codigo_enlace=huella(CODIGO_VERANO))
        assert enlace.fecha_hora_uso is None


# ############################################################################
# 12. SOLO VALE EL ÚLTIMO ENLACE DE CADA PROMOCIÓN — D-582
# ############################################################################

REEMPLAZADO = "El enlace ya no es válido: te enviamos uno más nuevo para esta promoción."


def mensaje_al_abrir(codigo, ahora=FEBRERO):
    """El mensaje con el que se rechaza abrir el enlace, o None si se abre."""
    try:
        EnlaceReserva.abrir(codigo, ahora=ahora)
    except ValidationError as error:
        return error.messages[0]
    return None


@pytest.mark.django_db
class TestSoloValeElUltimoEnlace:
    def test_un_aviso_nuevo_reemplaza_el_enlace_anterior(self, verano, carlos):
        """[CP-1136]"""
        laura = Cliente.crear(
            "Laura", "Fernández", "31222333", "laura.fernandez@correo.com", "3874555666"
        )
        guardar_enlace(laura, verano, "codigo-de-laura", en_hora(2026, 2, 15, 9, 30))
        tornillos = verano.productos.get(cod_producto="TOR001")
        with sin_avisos():
            otono = DescPorPlazo.crear([tornillos], "Otoño", 10, 1, 1, 31, 3)
        guardar_enlace(carlos, otono, "codigo-de-otono", en_hora(2026, 2, 15, 9, 30))

        assert mensaje_al_abrir(CODIGO_VERANO) is None

        guardar_enlace(carlos, verano, "codigo-nuevo", en_hora(2026, 2, 15, 10))
        assert mensaje_al_abrir(CODIGO_VERANO) == REEMPLAZADO
        assert mensaje_al_abrir("codigo-nuevo") is None

        assert mensaje_al_abrir("codigo-de-laura") is None
        assert mensaje_al_abrir("codigo-de-otono") is None

        guardar_enlace(carlos, verano, "codigo-que-no-salio", en_hora(2026, 2, 15, 11), False)
        assert mensaje_al_abrir("codigo-nuevo", en_hora(2026, 2, 15, 11)) == REEMPLAZADO

    def test_el_orden_de_los_controles_del_enlace_reemplazado(self, verano, carlos):
        """[CP-1137]"""
        guardar_enlace(carlos, verano, "codigo-nuevo", en_hora(2026, 2, 15, 10))

        assert mensaje_al_abrir(CODIGO_VERANO, en_hora(2026, 2, 17, 10)) == REEMPLAZADO

        EnlaceReserva.objects.filter(codigo_enlace=huella(CODIGO_VERANO)).update(
            fecha_hora_uso=en_hora(2026, 2, 15, 9, 30)
        )
        assert mensaje_al_abrir(CODIGO_VERANO) == USADO

    @freeze_time(FEBRERO)
    def test_no_se_reserva_con_un_enlace_reemplazado(self, verano, carlos):
        """[CP-1138]"""
        guardar_enlace(carlos, verano, "codigo-nuevo", en_hora(2026, 2, 15, 10))

        with pytest.raises(ValidationError) as rechazo:
            EnlaceReserva.reservar(CODIGO_VERANO, {"TOR001": Decimal("2")}, MOSTRADOS_VERANO)

        assert rechazo.value.messages == [REEMPLAZADO]
        assert not Reserva.objects.exists()
        enlace = EnlaceReserva.objects.get(codigo_enlace=huella(CODIGO_VERANO))
        assert enlace.fecha_hora_uso is None
        assert stock("TOR001") == Decimal("30")

    @freeze_time(FEBRERO)
    def test_desactivar_y_reactivar_solo_vale_el_enlace_del_ultimo_aviso(
        self, datos_tornillos, carlos, django_capture_on_commit_callbacks, mailoutbox
    ):
        """[CP-1139]"""
        tornillos = ProductoEmpaquetado.crear(**datos_tornillos)

        with django_capture_on_commit_callbacks(execute=True):
            verano = DescPorPlazo.crear([tornillos], "Verano", 20, 1, 1, 31, 3)
        assert len(mailoutbox) == 1

        with django_capture_on_commit_callbacks(execute=True):
            DescPorPlazo.objects.get(pk=verano.pk).desactivar()
        with django_capture_on_commit_callbacks(execute=True):
            DescPorPlazo.objects.get(pk=verano.pk).activar()
        assert len(mailoutbox) == 2

        primero, segundo = (
            re.search(r"/clientes/reservar/([^/\s]+)/", correo.body).group(1)
            for correo in mailoutbox
        )
        assert primero != segundo
        assert mensaje_al_abrir(primero) == REEMPLAZADO
        assert mensaje_al_abrir(segundo) is None
