"""
Pruebas de la confirmación de una reserva con Mercado Pago (paso 10d de ventas)
— Gestión Gama.

Pruebas de integración de la orden de pago de una reserva con los modelos de
ventas, descuentos, inventario y clientes: la orden y lo que aparta, lo que
impide crearla, la reserva con un cobro en curso, la revisión de las reservas,
la aprobación que registra la venta y confirma la reserva, el rechazo, la
cancelación y el vencimiento, los avisos repetidos y las operaciones
simultáneas.

Fuentes: CU-80 (secuencia alternativa 6 y excepción 6) y las decisiones del autor
D-515 a D-521 (con D-366 a D-371, D-496 a D-498 y D-505 a D-507).

Del código existente no se toma nada nuevo: el dato OrdenPago.reserva y
OrdenPago.crear_de_reserva son los de D-516; aprobar, terminar y vencer_pendientes,
los de la orden del paso 8 (D-368, D-370, D-371); los datos de las reservas, los
del paso 10b (conftest).

Fronteras simuladas (D-513, D-521): la reposición automática y el aviso de las
promociones; los correos quedan guardados en memoria; la fecha y la hora se
fijan; la pasarela es la simulada y el plazo del cobro es de 5 minutos.
"""

import threading
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core import mail
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from freezegun import freeze_time

from apps.descuentos.models import DescPorPlazo
from apps.inventario.models import Producto
from apps.ventas.models import HistorialDescuento, OrdenPago, Reserva, Venta
from apps.ventas.servicios import cancelar_reservas_obsoletas

from .conftest import en_noviembre, guardar_reserva_de_promocion, sin_avisos_de_promocion

EN_CURSO = "La reserva tiene un cobro con Mercado Pago en curso."
SIN_STOCK = "No hay stock suficiente para confirmar la reserva."
ANULADA = "La reserva ya está anulada."
CONFIRMADA = "La reserva ya fue confirmada."
OBSOLETA = 'La reserva RVA-00000001 se canceló: el descuento "Verano" dejó de estar vigente.'
CANCELACION = "Cancelación automática de reserva"


def estados():
    return dict(Reserva.objects.values_list("cod_reserva", "estado"))


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def lotes(descuento):
    return dict(descuento.producto.lotes.values_list("fecha_expiracion", "cant_unidades"))


def crear_orden(reserva, usuario):
    return OrdenPago.crear_de_reserva(usuario, Reserva.objects.get(pk=reserva.pk))


def confirmar(reserva, usuario):
    return Reserva.objects.get(pk=reserva.pk).confirmar(usuario, "Efectivo")


def en_otra_conexion(funcion):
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
def pasarela(settings):
    """La pasarela simulada, con el plazo del cobro de 5 minutos (D-521)."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = "secreto-de-prueba"
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


# ############################################################################
# 23. CONFIRMAR LA RESERVA CON MERCADO PAGO — CU-80, D-515 a D-521
# ############################################################################


@pytest.mark.django_db
class TestCobrarLaReservaConMercadoPago:
    def test_crear_la_orden_de_pago_de_una_reserva(
        self, reservas_de_promociones, ana, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-990]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.primera, ana)

        orden = OrdenPago.objects.get(pk=orden.pk)
        assert (
            orden.estado,
            orden.usuario,
            orden.reserva,
            orden.cargas,
            orden.precio_total,
            orden.fecha_hora_vencimiento,
        ) == (
            "Pendiente",
            ana,
            Reserva.objects.get(pk=datos.primera.pk),
            [],
            Decimal("3584.00"),
            en_noviembre(10, 10, 5),
        )
        [item] = orden.items_de_la_orden()
        assert (
            item.cod_producto,
            item.cantidad,
            item.precio_unit,
            item.descuento_id,
            item.porcentaje_desc,
            item.sub_total,
            item.descuento_monto,
            item.precio_total,
        ) == (
            "TOR001",
            Decimal("2"),
            Decimal("2240.00"),
            datos.verano.pk,
            20,
            Decimal("4480.00"),
            Decimal("896.00"),
            Decimal("3584.00"),
        )
        assert stock("TOR001") == Decimal("28")

        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.tercera, ana)

        assert lotes(datos.vencimiento) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("18"),
            date(2026, 12, 30): Decimal("30"),
        }
        assert stock("LAT004") == Decimal("58")
        apartado = {
            (codigo, date.fromisoformat(vence), Decimal(unidades))
            for codigo, lista in OrdenPago.objects.get(pk=orden.pk).lotes.items()
            for vence, unidades in lista
        }
        assert apartado == {("LAT004", date(2026, 11, 15), Decimal("2"))}

        assert not Venta.objects.exists()
        assert set(estados().values()) == {"Pendiente"}
        assert anuncios == []

    def test_lo_que_impide_crear_la_orden(
        self, reservas_de_promociones, ana, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-991]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)):
            Reserva.objects.get(pk=datos.tercera.pk).cancelar()
            with pytest.raises(ValidationError) as error:
                crear_orden(datos.tercera, ana)
        assert error.value.messages == [ANULADA]

        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("1"))
        with freeze_time(en_noviembre(10, 10)):
            with pytest.raises(ValidationError) as error:
                crear_orden(datos.primera, ana)
        assert error.value.messages == [f"{SIN_STOCK} TOR001: hay 1."]

        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("30"))
        with freeze_time(en_noviembre(12, 8)), django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ValidationError) as error:
                crear_orden(datos.primera, ana)
        assert error.value.messages == [OBSOLETA]
        assert estados()["RVA-00000001"] == "Anulada"
        assert [a["operacion"] for a in anuncios] == [CANCELACION]
        assert [correo.subject for correo in mail.outbox] == ["Cancelación de reserva RVA-00000001"]

        assert not OrdenPago.objects.exists()
        assert stock("TOR001") == Decimal("30")
        assert stock("LAT004") == Decimal("60")

    def test_la_reserva_con_un_cobro_en_curso(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-992]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            crear_orden(datos.primera, ana)

            for operacion in (
                lambda: confirmar(datos.primera, ana),
                lambda: Reserva.objects.get(pk=datos.primera.pk).cancelar(),
                lambda: crear_orden(datos.primera, ana),
            ):
                with pytest.raises(ValidationError) as error:
                    operacion()
                assert error.value.messages == [EN_CURSO]

        assert estados()["RVA-00000001"] == "Pendiente"
        assert OrdenPago.objects.count() == 1
        assert stock("TOR001") == Decimal("28")

        with freeze_time(en_noviembre(10, 10, 6)), django_capture_on_commit_callbacks(execute=True):
            confirmar(datos.primera, ana)

        assert OrdenPago.objects.get().estado == "Vencida"
        assert estados()["RVA-00000001"] == "Confirmada"
        assert stock("TOR001") == Decimal("28")

    def test_la_revision_saltea_la_reserva_con_un_cobro_en_curso(
        self, reservas_de_promociones, ana, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-993]"""
        datos = reservas_de_promociones
        with (
            freeze_time(en_noviembre(11, 23, 58)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            orden = crear_orden(datos.primera, ana)

        with freeze_time(en_noviembre(12, 0)), django_capture_on_commit_callbacks(execute=True):
            cancelar_reservas_obsoletas(date(2026, 11, 12))
            assert estados()["RVA-00000001"] == "Pendiente"

            orden.terminar(OrdenPago.Estado.RECHAZADA)
            assert stock("TOR001") == Decimal("30")

            cancelar_reservas_obsoletas(date(2026, 11, 12))

        assert estados()["RVA-00000001"] == "Anulada"
        assert [a["detalle"] for a in anuncios if a["operacion"] == CANCELACION] == [
            'RVA-00000001 (el descuento "Verano" dejó de estar vigente)'
        ]

    def test_aprobar_la_orden_registra_la_venta_y_confirma_la_reserva(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-994]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.primera, ana)

        # El producto leído de la base, como lo hace la pantalla de la modificación.
        tornillos = Producto.objects.get(pk=datos.tornillos.pk).obtener_inst_hija
        tornillos.modificar(
            nombre=tornillos.nombre,
            marca=tornillos.marca,
            modelo=tornillos.modelo,
            categoria=tornillos.categoria,
            tamano=tornillos.tamano,
            precio_compra=Decimal("1200.00"),
            cant_reposicion=tornillos.cant_reposicion,
        )
        with freeze_time(en_noviembre(10, 10, 2)), django_capture_on_commit_callbacks(execute=True):
            venta = OrdenPago.objects.get(pk=orden.pk).aprobar()

        venta = Venta.objects.get(pk=venta.pk)
        assert (
            venta.cod_venta,
            venta.estado,
            venta.usuario,
            venta.fecha_hora,
            venta.metodo_de_pago,
            venta.comentario,
            venta.cliente,
            venta.reserva,
            venta.clave_cobro,
        ) == (
            "VTA-00000001",
            "Exitosa",
            ana,
            en_noviembre(10, 10, 2),
            "Mercado Pago",
            None,
            datos.carlos,
            Reserva.objects.get(pk=datos.primera.pk),
            orden.clave_cobro,
        )
        assert (venta.precio_total, venta.ganancia) == (Decimal("3584.00"), Decimal("1184.00"))
        [item] = venta.items.all()
        assert (item.cod_producto, item.cantidad, item.precio_total, item.item_reserva) == (
            "TOR001",
            Decimal("2"),
            Decimal("3584.00"),
            datos.primera.items.get(),
        )
        [entrada] = HistorialDescuento.objects.filter(venta=venta)
        assert (entrada.nombre_descuento, entrada.porcentaje_desc, entrada.cant_vendida) == (
            "Verano",
            20,
            Decimal("2"),
        )
        orden = OrdenPago.objects.get(pk=orden.pk)
        assert (orden.estado, orden.venta) == ("Aprobada", venta)
        assert stock("TOR001") == Decimal("28")
        assert estados()["RVA-00000001"] == "Confirmada"
        # La fecha de finalización es la de la venta (D-1054).
        reserva = Reserva.objects.get(cod_reserva="RVA-00000001")
        assert reserva.fecha_hora_finalizacion == venta.fecha_hora == en_noviembre(10, 10, 2)

    def test_aprobar_termina_un_lote_que_tenia_otra_reserva(
        self, reservas_de_promociones, ana, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-995]"""
        datos = reservas_de_promociones
        guardar_reserva_de_promocion(
            4, datos.carlos, [(datos.latex, datos.vencimiento, "1", date(2026, 11, 12))]
        )
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.segunda, ana)
            cancelar_reservas_obsoletas(date(2026, 11, 10))
            assert estados()["RVA-00000004"] == "Pendiente"

            OrdenPago.objects.get(pk=orden.pk).aprobar()

        assert estados()["RVA-00000002"] == "Confirmada"
        assert estados()["RVA-00000004"] == "Anulada"
        assert [a["detalle"] for a in anuncios if a["operacion"] == CANCELACION] == [
            'RVA-00000004 (el descuento "Vencimiento latex" dejó de estar vigente)'
        ]

    def test_rechazar_cancelar_y_vencer_la_orden(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-996]"""
        datos = reservas_de_promociones
        for estado in (OrdenPago.Estado.RECHAZADA, OrdenPago.Estado.CANCELADA):
            with (
                freeze_time(en_noviembre(10, 10)),
                django_capture_on_commit_callbacks(execute=True),
            ):
                orden = crear_orden(datos.tercera, ana)
                orden.terminar(estado)
            assert OrdenPago.objects.get(pk=orden.pk).estado == estado
            assert lotes(datos.vencimiento)[date(2026, 11, 15)] == Decimal("20")
            assert stock("LAT004") == Decimal("60")

        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.tercera, ana)
        with freeze_time(en_noviembre(10, 10, 6)), django_capture_on_commit_callbacks(execute=True):
            OrdenPago.vencer_pendientes()

        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        assert lotes(datos.vencimiento)[date(2026, 11, 15)] == Decimal("20")
        assert stock("LAT004") == Decimal("60")
        assert not Venta.objects.exists()
        assert estados()["RVA-00000003"] == "Pendiente"

    def test_avisos_repetidos_y_fuera_de_plazo(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-997]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.primera, ana)
            OrdenPago.objects.get(pk=orden.pk).aprobar()
            with pytest.raises(ValidationError):
                OrdenPago.objects.get(pk=orden.pk).aprobar()
        assert Venta.objects.count() == 1

        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(datos.tercera, ana)
        with freeze_time(en_noviembre(10, 10, 6)), django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ValidationError) as error:
                OrdenPago.objects.get(pk=orden.pk).aprobar()

        assert error.value.messages == ["El pago no se confirmó dentro del plazo."]
        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        assert lotes(datos.vencimiento)[date(2026, 11, 15)] == Decimal("20")
        assert estados()["RVA-00000003"] == "Pendiente"
        assert Venta.objects.count() == 1

    def test_la_orden_de_un_item_sin_lote_de_un_producto_con_lotes(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-1008]"""
        datos = reservas_de_promociones
        with sin_avisos_de_promocion():
            pintura = DescPorPlazo.crear([datos.latex], "Pintura", 30, 1, 11, 20, 11)
        cuarta = guardar_reserva_de_promocion(4, datos.carlos, [(datos.latex, pintura, "3", None)])
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            orden = crear_orden(cuarta, ana)

        # El lote del 12/11 está todo reservado por RVA-00000002: salen del 15/11.
        assert lotes(datos.vencimiento) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("17"),
            date(2026, 12, 30): Decimal("30"),
        }
        assert stock("LAT004") == Decimal("57")

        with freeze_time(en_noviembre(10, 10, 1)), django_capture_on_commit_callbacks(execute=True):
            OrdenPago.objects.get(pk=orden.pk).terminar(OrdenPago.Estado.RECHAZADA)

        assert lotes(datos.vencimiento) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("20"),
            date(2026, 12, 30): Decimal("30"),
        }
        assert stock("LAT004") == Decimal("60")
        assert estados()["RVA-00000004"] == "Pendiente"

    def test_lo_que_cambia_entre_el_control_y_la_creacion_de_la_orden(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-1010]"""
        datos = reservas_de_promociones
        controlar = Reserva.controlar_confirmacion

        def controlar_y_vender(reserva, fecha=None):
            # El control previo real y, apenas termina, otra venta (D-514).
            controlar(reserva, fecha)
            Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("1"))

        with (
            freeze_time(en_noviembre(10, 10)),
            django_capture_on_commit_callbacks(execute=True),
            patch.object(Reserva, "controlar_confirmacion", controlar_y_vender),
        ):
            with pytest.raises(ValidationError) as error:
                crear_orden(datos.primera, ana)

        assert error.value.messages == [f"{SIN_STOCK} TOR001: hay 1."]
        assert not OrdenPago.objects.exists()
        assert stock("TOR001") == Decimal("1")
        assert estados()["RVA-00000001"] == "Pendiente"


@pytest.mark.django_db(transaction=True)
class TestOperacionesSimultaneasConLaOrden:
    @freeze_time(en_noviembre(10, 10))
    def test_crear_la_orden_y_confirmar_con_efectivo(self, reservas_de_promociones, ana):
        """[CP-998] paso 1"""
        datos = reservas_de_promociones
        with transaction.atomic():
            crear_orden(datos.primera, ana)
            hilo, salida = en_otra_conexion(lambda: confirmar(datos.primera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError), salida
        assert salida["error"].messages == [EN_CURSO]
        assert not Venta.objects.exists()

    @freeze_time(en_noviembre(10, 10))
    def test_aprobar_la_orden_y_cancelar_la_reserva(self, reservas_de_promociones, ana):
        """[CP-998] paso 2"""
        datos = reservas_de_promociones
        orden = crear_orden(datos.primera, ana)
        with transaction.atomic():
            OrdenPago.objects.get(pk=orden.pk).aprobar()
            hilo, salida = en_otra_conexion(
                lambda: Reserva.objects.get(pk=datos.primera.pk).cancelar()
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError), salida
        assert salida["error"].messages == [CONFIRMADA]
        assert Venta.objects.count() == 1

    @freeze_time(en_noviembre(10, 10))
    def test_los_bloqueos_al_crear_la_orden(self, reservas_de_promociones, ana):
        """[CP-1009] paso 1"""
        datos = reservas_de_promociones

        def bloquear_la_reserva_sin_esperar():
            with transaction.atomic():
                Reserva.objects.select_for_update(nowait=True).get(pk=datos.primera.pk)

        with transaction.atomic():
            list(Producto.objects.select_for_update().filter(cod_producto="TOR001"))
            hilo, salida = en_otra_conexion(lambda: crear_orden(datos.primera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
            tercera, bloqueo = en_otra_conexion(bloquear_la_reserva_sin_esperar)
            tercera.join(timeout=30)
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in bloqueo, bloqueo
        assert "error" not in salida, salida
        assert OrdenPago.objects.get().estado == "Pendiente"

    @freeze_time(en_noviembre(10, 10))
    def test_una_cancelacion_y_la_creacion_de_la_orden(self, reservas_de_promociones, ana):
        """[CP-1009] paso 2"""
        datos = reservas_de_promociones
        with transaction.atomic():
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
            hilo, salida = en_otra_conexion(lambda: crear_orden(datos.primera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError), salida
        assert salida["error"].messages == [ANULADA]
        assert not OrdenPago.objects.exists()
        assert stock("TOR001") == Decimal("30")
