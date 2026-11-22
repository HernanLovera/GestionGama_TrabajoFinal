"""
Pruebas de la confirmación de una reserva con efectivo (paso 10c de ventas) —
Gestión Gama.

Pruebas de integración de Reserva.confirmar con los modelos de ventas,
descuentos, inventario y clientes: la venta que se registra tal como la reserva,
los lotes que se descuentan, el stock que no alcanza, el resguardo de la reserva
obsoleta, la reserva que ya no está pendiente, las operaciones simultáneas, el
lote que se termina y la anulación de la venta.

Fuentes: CU-80, CO-90 a CO-92, CU-126 y las decisiones del autor D-504 a D-508
y D-512 (con D-497 y D-498).

Del código existente no se toma nada nuevo: el nombre y los datos de
Reserva.confirmar son los de D-508; los datos de las reservas, los del paso 10b
(conftest).

Fronteras simuladas (D-513): la reposición automática y el aviso de las
promociones; los correos quedan guardados en memoria; la fecha y la hora se
fijan. Lo que otro usuario cambia en el medio, envolviendo el control real
(D-514).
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

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import Lote
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import HistorialDescuento, Reserva, Venta

from .conftest import en_noviembre, guardar_reserva_de_promocion, sin_avisos_de_promocion

SIN_STOCK = "No hay stock suficiente para confirmar la reserva."
ANULADA = "La reserva ya está anulada."
CONFIRMADA = "La reserva ya fue confirmada."
OBSOLETA = 'La reserva RVA-00000001 se canceló: el descuento "Verano" dejó de estar vigente.'


def estados():
    return dict(Reserva.objects.values_list("cod_reserva", "estado"))


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def lotes(descuento):
    return dict(descuento.producto.lotes.values_list("fecha_expiracion", "cant_unidades"))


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


def con_un_cambio_despues_del_control(cambio):
    """
    El control previo de la confirmación, el real, y apenas termina, el cambio
    que hace otro usuario (D-514).
    """
    controlar = Reserva.controlar_confirmacion

    def controlar_y_cambiar(reserva, fecha=None):
        controlar(reserva, fecha)
        cambio()

    return patch.object(Reserva, "controlar_confirmacion", controlar_y_cambiar)


# ############################################################################
# 22. CONFIRMAR LA RESERVA — CU-80, D-504 a D-508, D-512
# ############################################################################


@pytest.mark.django_db
class TestConfirmarLaReserva:
    def test_confirmar_registra_la_venta_tal_como_la_reserva(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-965]"""
        datos = reservas_de_promociones
        tornillos = datos.tornillos
        tornillos.modificar(
            nombre=tornillos.nombre,
            marca=tornillos.marca,
            modelo=tornillos.modelo,
            categoria=tornillos.categoria,
            tamano=tornillos.tamano,
            precio_compra=Decimal("1200.00"),
            cant_reposicion=tornillos.cant_reposicion,
        )
        assert Producto.objects.get(pk=tornillos.pk).precio_venta == Decimal("2688.00")

        reserva = Reserva.objects.get(pk=datos.primera.pk)
        # El reloj va 5 minutos adelante de la fecha y hora indicada: la venta y
        # la finalización de la reserva toman la indicada.
        with (
            freeze_time(en_noviembre(10, 10, 5)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            venta = reserva.confirmar(ana, "Efectivo", en_noviembre(10, 10))

        # También la reserva con la que se confirmó queda confirmada, con la
        # fecha y hora de la venta como fecha de finalización (D-1054).
        assert reserva.estado == "Confirmada"
        assert reserva.fecha_hora_finalizacion == en_noviembre(10, 10)
        assert (
            Reserva.objects.get(pk=reserva.pk).fecha_hora_finalizacion
            == Venta.objects.get(pk=venta.pk).fecha_hora
        )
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
        ) == (
            "VTA-00000001",
            "Exitosa",
            ana,
            en_noviembre(10, 10),
            "Efectivo",
            None,
            datos.carlos,
            Reserva.objects.get(pk=datos.primera.pk),
        )
        assert (venta.subtotal, venta.descuento_total, venta.precio_total, venta.ganancia) == (
            Decimal("4480.00"),
            Decimal("896.00"),
            Decimal("3584.00"),
            Decimal("1184.00"),
        )
        [item] = venta.items.all()
        assert (
            item.cod_producto,
            item.cantidad,
            item.precio_unit,
            item.descuento_id,
            item.porcentaje_desc,
            item.sub_total,
            item.descuento_monto,
            item.precio_total,
            item.item_reserva,
        ) == (
            "TOR001",
            Decimal("2"),
            Decimal("2240.00"),
            datos.verano.pk,
            20,
            Decimal("4480.00"),
            Decimal("896.00"),
            Decimal("3584.00"),
            datos.primera.items.get(),
        )
        [entrada] = HistorialDescuento.objects.filter(venta=venta)
        assert (entrada.nombre_descuento, entrada.porcentaje_desc, entrada.cant_vendida) == (
            "Verano",
            20,
            Decimal("2"),
        )
        assert stock("TOR001") == Decimal("28")
        assert estados()["RVA-00000001"] == "Confirmada"

    def test_los_lotes_que_descuenta_la_confirmacion(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-966]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            confirmar(datos.tercera, ana)

        assert lotes(datos.vencimiento) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("18"),
            date(2026, 12, 30): Decimal("30"),
        }
        assert stock("LAT004") == Decimal("58")

    def test_no_hay_stock_suficiente(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-967]"""
        datos = reservas_de_promociones
        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("1"))
        with freeze_time(en_noviembre(10, 10)):
            with pytest.raises(ValidationError) as error:
                confirmar(datos.primera, ana)
        assert error.value.messages == [f"{SIN_STOCK} TOR001: hay 1."]

        with sin_avisos_de_promocion():
            datos.vencimiento.producto.cargar_lotes(
                [
                    (Decimal("10"), date(2026, 11, 12)),
                    (Decimal("1"), date(2026, 11, 15)),
                    (Decimal("49"), date(2026, 12, 30)),
                ],
                fecha=date(2026, 11, 10),
            )
        with freeze_time(en_noviembre(10, 10)):
            with pytest.raises(ValidationError) as error:
                confirmar(datos.tercera, ana)
        assert error.value.messages == [f"{SIN_STOCK} LAT004: el lote del 15/11/2026 tiene 1."]

        assert not Venta.objects.exists()
        assert (stock("TOR001"), stock("LAT004")) == (Decimal("1"), Decimal("60"))
        assert set(estados().values()) == {"Pendiente"}

    def test_el_lote_de_otro_producto_que_vence_el_mismo_dia_no_cuenta(
        self, reservas_de_promociones, ana
    ):
        """[CP-1325]"""
        datos = reservas_de_promociones
        with sin_avisos_de_promocion():
            # LAT005 tiene 1 unidad que vence el 15/11; LAT004 tiene 20 ese mismo día.
            esmalte = ProductoEmpaquetado.crear(
                **dict(
                    datos.paquete,
                    nombre="Esmalte sintetico 1 L",
                    cod_producto="LAT005",
                    es_expirable=True,
                    cant_stock=Decimal("10"),
                )
            )
            esmalte.cargar_lotes(
                [(Decimal("1"), date(2026, 11, 15)), (Decimal("9"), date(2026, 12, 30))],
                fecha=date(2026, 11, 10),
            )
            vto_esmalte = DescPorExpiracion.crear("Vencimiento esmalte", 20, 10, esmalte)
        cuarta = guardar_reserva_de_promocion(
            4, datos.carlos, [(esmalte, vto_esmalte, "2", date(2026, 11, 15))]
        )

        with freeze_time(en_noviembre(10, 10)):
            with pytest.raises(ValidationError) as error:
                confirmar(cuarta, ana)

        assert error.value.messages == [f"{SIN_STOCK} LAT005: el lote del 15/11/2026 tiene 1."]
        assert not Venta.objects.exists()
        assert estados()["RVA-00000004"] == "Pendiente"
        assert lotes(datos.vencimiento)[date(2026, 11, 15)] == Decimal("20")

    def test_una_reserva_obsoleta_no_se_confirma_se_cancela(
        self, reservas_de_promociones, ana, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-968]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(12, 8)), django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ValidationError) as error:
                confirmar(datos.primera, ana)

        assert error.value.messages == [OBSOLETA]
        assert estados()["RVA-00000001"] == "Anulada"
        assert [a["operacion"] for a in anuncios] == ["Cancelación automática de reserva"]
        assert [correo.subject for correo in mail.outbox] == ["Cancelación de reserva RVA-00000001"]
        assert not Venta.objects.exists()
        assert stock("TOR001") == Decimal("30")

    def test_una_reserva_que_ya_no_esta_pendiente(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-969]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
            with pytest.raises(ValidationError) as error:
                confirmar(datos.primera, ana)
            assert error.value.messages == [ANULADA]

            confirmar(datos.tercera, ana)
            with pytest.raises(ValidationError) as error:
                confirmar(datos.tercera, ana)
            assert error.value.messages == [CONFIRMADA]

        assert Venta.objects.count() == 1

    def test_confirmar_descuenta_un_lote_que_tenia_otra_reserva(
        self, reservas_de_promociones, ana, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-971]"""
        datos = reservas_de_promociones
        guardar_reserva_de_promocion(
            4, datos.carlos, [(datos.latex, datos.vencimiento, "1", date(2026, 11, 12))]
        )
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            confirmar(datos.segunda, ana)

        assert estados()["RVA-00000002"] == "Confirmada"
        assert date(2026, 11, 12) not in lotes(datos.vencimiento)
        assert estados()["RVA-00000004"] == "Anulada"
        assert [
            a["detalle"] for a in anuncios if a["operacion"] == "Cancelación automática de reserva"
        ] == ['RVA-00000004 (el descuento "Vencimiento latex" dejó de estar vigente)']
        assert stock("LAT004") == Decimal("45")

    def test_anular_la_venta_de_una_reserva(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-972]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            venta = confirmar(datos.primera, ana)
            Venta.objects.get(pk=venta.pk).anular("Devolución", "")

        assert Venta.objects.get(pk=venta.pk).estado == "Anulada"
        assert estados()["RVA-00000001"] == "Confirmada"

    def test_lo_que_cambia_entre_el_control_y_la_confirmacion(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-981]"""
        datos = reservas_de_promociones

        def otra_venta():
            Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("1"))

        def otros_lotes():
            with sin_avisos_de_promocion():
                datos.vencimiento.producto.cargar_lotes(
                    [(Decimal("10"), date(2026, 11, 12)), (Decimal("50"), date(2026, 12, 30))],
                    fecha=date(2026, 11, 10),
                )

        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            with con_un_cambio_despues_del_control(otra_venta):
                with pytest.raises(ValidationError) as error:
                    confirmar(datos.primera, ana)
            assert error.value.messages == [f"{SIN_STOCK} TOR001: hay 1."]

            with con_un_cambio_despues_del_control(otros_lotes):
                with pytest.raises(ValidationError) as error:
                    confirmar(datos.tercera, ana)
            # Al cargar los lotes de nuevo se revisan las reservas: RVA-00000002 y
            # RVA-00000003, con items del lote que dejó de existir, se cancelan.
            assert error.value.messages == [ANULADA]

        assert not Venta.objects.exists()
        assert (stock("TOR001"), stock("LAT004")) == (Decimal("1"), Decimal("60"))
        assert lotes(datos.vencimiento) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 12, 30): Decimal("50"),
        }
        assert estados() == {
            "RVA-00000001": "Pendiente",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Anulada",
        }

    def test_el_item_sin_lote_de_un_producto_con_lotes(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-983]"""
        datos = reservas_de_promociones
        with sin_avisos_de_promocion():
            pintura = DescPorPlazo.crear([datos.latex], "Pintura", 30, 1, 11, 20, 11)
        cuarta = guardar_reserva_de_promocion(4, datos.carlos, [(datos.latex, pintura, "3", None)])
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            confirmar(cuarta, ana)

        # El lote del 12/11 está todo reservado por RVA-00000002: salen del 15/11.
        assert lotes(datos.vencimiento) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("17"),
            date(2026, 12, 30): Decimal("30"),
        }
        assert stock("LAT004") == Decimal("57")

    def test_el_lote_que_se_termina_actualiza_el_descuento(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-984]"""
        datos = reservas_de_promociones
        cuarta = guardar_reserva_de_promocion(
            4,
            datos.carlos,
            [
                (datos.latex, datos.vencimiento, "10", date(2026, 11, 12)),
                (datos.latex, datos.vencimiento, "20", date(2026, 11, 15)),
            ],
        )
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            confirmar(cuarta, ana)

        assert lotes(datos.vencimiento) == {date(2026, 12, 30): Decimal("30")}
        assert DescPorExpiracion.objects.get(pk=datos.vencimiento.pk).estado_desc == "Inactivo"
        assert (estados()["RVA-00000002"], estados()["RVA-00000003"]) == ("Anulada", "Anulada")

    def test_la_fecha_de_la_confirmacion(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-985]"""
        datos = reservas_de_promociones
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ValidationError) as error:
                Reserva.objects.get(pk=datos.primera.pk).confirmar(
                    ana, "Efectivo", fecha_hora=en_noviembre(12, 10)
                )

        assert error.value.messages == [OBSOLETA]
        assert estados()["RVA-00000001"] == "Anulada"
        assert not Venta.objects.exists()

    def test_una_reserva_cancelada_despues_de_leerla(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-986]"""
        datos = reservas_de_promociones
        leida = Reserva.objects.get(pk=datos.primera.pk)
        with freeze_time(en_noviembre(10, 10)):
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
        with freeze_time(en_noviembre(12, 10)), django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ValidationError) as error:
                leida.confirmar(ana, "Efectivo")

        assert error.value.messages == [ANULADA]
        assert mail.outbox == []
        assert not Venta.objects.exists()

    def test_el_stock_justo_alcanza(
        self, reservas_de_promociones, ana, django_capture_on_commit_callbacks
    ):
        """[CP-989]"""
        datos = reservas_de_promociones
        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("2"))
        with freeze_time(en_noviembre(10, 10)), django_capture_on_commit_callbacks(execute=True):
            confirmar(datos.primera, ana)

        assert Venta.objects.count() == 1
        assert estados()["RVA-00000001"] == "Confirmada"
        assert stock("TOR001") == Decimal("0")


@pytest.mark.django_db(transaction=True)
class TestConfirmacionesSimultaneas:
    @freeze_time(en_noviembre(10, 10))
    def test_dos_confirmaciones_simultaneas(self, reservas_de_promociones, ana):
        """[CP-970] paso 1"""
        datos = reservas_de_promociones
        with transaction.atomic():
            confirmar(datos.primera, ana)
            hilo, salida = en_otra_conexion(lambda: confirmar(datos.primera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [CONFIRMADA]
        assert Venta.objects.count() == 1

    @freeze_time(en_noviembre(10, 10))
    def test_una_confirmacion_y_una_cancelacion(self, reservas_de_promociones, ana):
        """[CP-970] paso 2"""
        datos = reservas_de_promociones
        with transaction.atomic():
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
            hilo, salida = en_otra_conexion(lambda: confirmar(datos.primera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [ANULADA]
        assert not Venta.objects.exists()

    @freeze_time(en_noviembre(10, 10))
    def test_el_orden_de_los_bloqueos(self, reservas_de_promociones, ana):
        """[CP-982] paso 1"""
        datos = reservas_de_promociones

        def bloquear_la_reserva_sin_esperar():
            with transaction.atomic():
                Reserva.objects.select_for_update(nowait=True).get(pk=datos.primera.pk)

        with transaction.atomic():
            list(Producto.objects.select_for_update().filter(cod_producto="TOR001"))
            hilo, salida = en_otra_conexion(lambda: confirmar(datos.primera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
            tercera, bloqueo = en_otra_conexion(bloquear_la_reserva_sin_esperar)
            tercera.join(timeout=30)
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in bloqueo, bloqueo
        assert "error" not in salida, salida
        assert Venta.objects.count() == 1
        assert estados()["RVA-00000001"] == "Confirmada"

    @freeze_time(en_noviembre(10, 10))
    def test_descuenta_del_lote_ya_modificado(self, reservas_de_promociones, ana):
        """[CP-982] paso 2"""
        datos = reservas_de_promociones
        with transaction.atomic():
            Lote.objects.filter(
                producto=datos.vencimiento.producto, fecha_expiracion=date(2026, 11, 15)
            ).update(cant_unidades=Decimal("15"))
            hilo, salida = en_otra_conexion(lambda: confirmar(datos.tercera, ana))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in salida, salida
        assert lotes(datos.vencimiento)[date(2026, 11, 15)] == Decimal("13")
