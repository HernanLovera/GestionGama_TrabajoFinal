"""
Pruebas de la cancelación automática de las reservas y del correo de la
cancelación (paso 10b de ventas) — Gestión Gama.

Pruebas de integración de la revisión de las reservas con los modelos de
ventas, descuentos, inventario y clientes: cuándo una reserva queda obsoleta,
las operaciones que la revisan, el anuncio, el correo al cliente y su falla, y
las operaciones simultáneas. También el correo de la cancelación a mano.

Fuentes: CU-126, CU-81 paso 5, RNF-17 y las decisiones del autor D-494 a D-501
(con D-312, D-463, D-479 y D-480).

Del código existente no se toma nada nuevo: el nombre de la revisión
(cancelar_reservas_obsoletas) es el de D-496; las operaciones que la llaman son
las que ya existen (registrar una venta, cargar lotes, modificar un descuento
por expiración, fraccionar, aprobar una orden de Mercado Pago y la tarea
diaria), y las direcciones de la cancelación a mano, las del paso 10a.

Fronteras simuladas (D-501): la reposición automática y el aviso de las
promociones; los correos quedan guardados en memoria y la falla del correo se
simula con un envío que falla para esa dirección; la pasarela es la simulada.
"""

import threading
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from celery.schedules import crontab
from django.core import mail
from django.core.mail.backends.locmem import EmailBackend
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.urls import reverse
from django.db.models import F
from django.utils import timezone
from freezegun import freeze_time

from apps.clientes.models import Cliente
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.descuentos.tasks import revisar_descuentos
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.ventas.models import HistorialDescuento, ItemReserva, OrdenPago, Reserva, Venta
from apps.ventas import servicios, tasks
from apps.ventas.servicios import cancelar_reservas_obsoletas
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .conftest import vender

CENTAVOS = Decimal("0.01")
CANCELA = "Cancelación automática de reserva"
ASUNTO = "Cancelación de reserva RVA-00000001"
CUERPO_AUTO = (
    'Hola Carlos:\n\nTu reserva RVA-00000001 fue cancelada porque el descuento "Verano" '
    "dejó de estar vigente.\n\n-Gama"
)
CUERPO_MANUAL = "Hola Carlos:\n\nTe informamos que tu reserva RVA-00000001 fue cancelada.\n\n-Gama"
AVISO_FALLA = {
    "usuario": None,
    "operacion": "Correo no enviado",
    "detalle": "RVA-00000001: contactar a Carlos Benítez (3758421100) de forma manual",
    "exito": True,
    "error": None,
}


# ---------------------------------------------------------------------------- ayudas


def en_hora(anio, mes, dia, hora, minuto=0):
    return timezone.make_aware(datetime(anio, mes, dia, hora, minuto))


def importes(precio, cantidad, porcentaje):
    sub_total = (precio * cantidad).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    monto = (sub_total * porcentaje / 100).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    return sub_total, monto, sub_total - monto


def guardar_reserva(numero, cliente, renglones):
    """
    Guarda en la base la reserva pendiente RVA-<numero> del cliente, con los
    importes que calcula el alta: cada renglón es (producto, descuento, cantidad,
    fecha del lote o None).
    """
    items = []
    for producto, descuento, cantidad, lote in renglones:
        sub_total, monto, total = importes(
            producto.precio_venta, Decimal(cantidad), descuento.porcentaje_desc
        )
        items.append(
            ItemReserva(
                producto=producto,
                descuento=descuento,
                cantidad=Decimal(cantidad),
                precio_unit=producto.precio_venta,
                porcentaje_desc=descuento.porcentaje_desc,
                sub_total=sub_total,
                descuento_monto=monto,
                precio_total=total,
                nombre_producto=producto.nombre,
                cod_producto=producto.cod_producto,
                tipo_producto=producto.tipo_producto,
                fecha_expiracion_lote=lote,
            )
        )
    subtotal = sum(item.sub_total for item in items)
    descuento_total = sum(item.descuento_monto for item in items)
    reserva = Reserva.objects.create(
        cod_reserva=f"RVA-{numero:08d}",
        cliente=cliente,
        subtotal=subtotal,
        descuento_total=descuento_total,
        precio_total=subtotal - descuento_total,
        fecha_hora_reservado=en_hora(2026, 11, 10, 9),
        estado=Reserva.Estado.PENDIENTE,
    )
    for item in items:
        item.reserva = reserva
        item.save()
    return reserva


def estados():
    return dict(Reserva.objects.values_list("cod_reserva", "estado"))


def cancelaciones(anuncios):
    return [a for a in anuncios if a["operacion"] == CANCELA]


def sin_avisos():
    """Las operaciones de los descuentos no piden el aviso de la promoción."""
    return patch("apps.clientes.servicios.notificar_promocion")


def en_otra_conexion(funcion):
    """Ejecuta la función en otro hilo, con su propia conexión a la base."""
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


class EnvioQueFallaPara(EmailBackend):
    """Guarda los correos en memoria, salvo los dirigidos a FALLAN, que fallan."""

    FALLAN = set()

    def send_messages(self, messages):
        for mensaje in messages:
            if set(mensaje.to) & self.FALLAN:
                raise SMTPException("el servidor de correo no responde")
        return super().send_messages(messages)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def correo_que_falla(settings):
    settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFallaPara"
    EnvioQueFallaPara.FALLAN = {"carlos.benitez@correo.com"}
    yield
    EnvioQueFallaPara.FALLAN = set()


@pytest.fixture
def pasarela(settings):
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = "secreto-de-prueba"
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


@pytest.fixture
def datos_paquete(db):
    """Datos de un empaquetado: precio de compra 1000, venta 2240,00 (factor 2,24)."""
    FormulaCalculo.obtener_formula()
    return {
        "nombre": "Caja de tornillos 6x40",
        "cod_producto": "TOR001",
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="B640"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="6x40 mm"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": False,
        "cant_paquete": Decimal("100"),
        "cant_reposicion": 20,
        "cant_stock": Decimal("30"),
        "umbral_minimo": 5,
    }


@pytest.fixture
def datos(datos_paquete):
    """
    Carlos Benítez, el gerente, Verano (TOR001, del 01/11 al 11/11), Vencimiento
    latex (LAT004, lotes del 12/11, 15/11 y 30/12) y las reservas RVA-00000001
    (TOR001 2), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del 15/11) y
    RVA-00000003 (LAT004 2 del lote del 15/11).
    """

    class Datos:
        pass

    d = Datos()
    d.carlos = Cliente.crear(
        "Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100"
    )
    d.gerente = crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")
    d.cajero = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")
    d.tornillos = ProductoEmpaquetado.crear(**datos_paquete)
    d.latex = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("60"),
        )
    )
    with sin_avisos():
        d.verano = DescPorPlazo.crear([d.tornillos], "Verano", 20, 1, 11, 11, 11)
        d.vencimiento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, d.latex)
        d.vencimiento.producto.cargar_lotes(
            [
                (Decimal("10"), date(2026, 11, 12)),
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("30"), date(2026, 12, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
    d.primera = guardar_reserva(1, d.carlos, [(d.tornillos, d.verano, "2", None)])
    d.segunda = guardar_reserva(
        2,
        d.carlos,
        [
            (d.latex, d.vencimiento, "10", date(2026, 11, 12)),
            (d.latex, d.vencimiento, "5", date(2026, 11, 15)),
        ],
    )
    d.tercera = guardar_reserva(3, d.carlos, [(d.latex, d.vencimiento, "2", date(2026, 11, 15))])
    return d


PENDIENTES = {
    "RVA-00000001": "Pendiente",
    "RVA-00000002": "Pendiente",
    "RVA-00000003": "Pendiente",
}


# ############################################################################
# 20. CANCELACIÓN AUTOMÁTICA DE LAS RESERVAS — CU-126, D-495 a D-498
# ############################################################################


@pytest.mark.django_db
class TestCancelacionAutomatica:
    def test_una_reserva_vigente_no_se_cancela(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-948]"""
        with django_capture_on_commit_callbacks(execute=True):
            assert cancelar_reservas_obsoletas(date(2026, 11, 10)) == []
        assert estados() == PENDIENTES

        with django_capture_on_commit_callbacks(execute=True), sin_avisos():
            datos.vencimiento.producto.cargar_lotes(
                [
                    (Decimal("8"), date(2026, 11, 12)),
                    (Decimal("20"), date(2026, 11, 15)),
                    (Decimal("32"), date(2026, 12, 30)),
                ],
                fecha=date(2026, 11, 10),
            )
            assert cancelar_reservas_obsoletas(date(2026, 11, 10)) == []

        assert estados() == PENDIENTES
        assert cancelaciones(anuncios) == []
        assert mail.outbox == []

    def test_termina_el_periodo_de_un_plazo(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-949]"""
        items = list(datos.primera.items.values())

        with (
            django_capture_on_commit_callbacks(execute=True),
            freeze_time(en_hora(2026, 11, 12, 0, 5)),
        ):
            canceladas = cancelar_reservas_obsoletas(date(2026, 11, 12))

        assert [reserva.cod_reserva for reserva in canceladas] == ["RVA-00000001"]
        assert estados() == dict(PENDIENTES, **{"RVA-00000001": "Anulada"})
        primera = Reserva.objects.get(pk=datos.primera.pk)
        assert primera.fecha_hora_finalizacion == en_hora(2026, 11, 12, 0, 5)
        assert [
            reserva.fecha_hora_finalizacion
            for reserva in Reserva.objects.exclude(pk=datos.primera.pk).order_by("pk")
        ] == [None, None]
        assert (primera.subtotal, primera.descuento_total, primera.precio_total) == (
            Decimal("4480.00"),
            Decimal("896.00"),
            Decimal("3584.00"),
        )
        assert list(primera.items.values()) == items
        assert cancelaciones(anuncios) == [
            {
                "usuario": None,
                "operacion": CANCELA,
                "detalle": 'RVA-00000001 (el descuento "Verano" dejó de estar vigente)',
                "exito": True,
                "error": None,
            }
        ]

    def test_un_lote_se_termina_con_una_venta(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-950]"""
        with freeze_time(en_hora(2026, 11, 10, 10)):
            with patch.object(
                HistorialDescuento, "registrar_entrada_desc", side_effect=RuntimeError("falla")
            ):
                with pytest.raises(RuntimeError):
                    vender(datos.cajero, [("LAT004", Decimal("10"))], en_hora(2026, 11, 10, 10))
            assert estados() == PENDIENTES

            with django_capture_on_commit_callbacks(execute=True):
                vender(datos.cajero, [("LAT004", Decimal("10"))], en_hora(2026, 11, 10, 10))

        # La venta no toca el lote reservado del 12/11: sale de lo libre del 15/11.
        assert dict(
            datos.vencimiento.producto.lotes.values_list("fecha_expiracion", "cant_unidades")
        ) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("10"),
            date(2026, 12, 30): Decimal("30"),
        }
        assert estados() == PENDIENTES
        assert cancelaciones(anuncios) == []

    def test_un_lote_queda_fuera_de_la_anticipacion(
        self, datos, django_capture_on_commit_callbacks
    ):
        """[CP-951]"""
        with django_capture_on_commit_callbacks(execute=True), sin_avisos():
            datos.vencimiento.modificar("Vencimiento latex", 25, 3, fecha=date(2026, 11, 10))

        assert estados() == {
            "RVA-00000001": "Pendiente",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Anulada",
        }

    def test_otras_operaciones_que_quitan_un_lote(
        self, datos, datos_paquete, django_capture_on_commit_callbacks
    ):
        """[CP-952]"""
        with django_capture_on_commit_callbacks(execute=True), sin_avisos():
            datos.vencimiento.producto.cargar_lotes(
                [(Decimal("20"), date(2026, 11, 15)), (Decimal("40"), date(2026, 12, 30))],
                fecha=date(2026, 11, 10),
            )
        assert estados()["RVA-00000002"] == "Anulada"

        bolsa = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                cant_paquete=Decimal("25"),
                es_expirable=True,
                es_fraccionable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("2"),
            )
        )
        with sin_avisos():
            vto_cemento = DescPorExpiracion.crear("Vto cemento", 10, 10, bolsa)
            vto_cemento.producto.cargar_lotes(
                [(Decimal("2"), date(2026, 11, 13))], fecha=date(2026, 11, 10)
            )
        guardar_reserva(4, datos.carlos, [(bolsa, vto_cemento, "1", date(2026, 11, 13))])

        with freeze_time(en_hora(2026, 11, 10, 10)):
            with django_capture_on_commit_callbacks(execute=True):
                ProductoEmpaquetado.objects.get(pk=bolsa.pk).fraccionar(1)
            assert estados()["RVA-00000004"] == "Pendiente"

            # La bolsa que queda está reservada: no se puede fraccionar.
            with pytest.raises(ValidationError) as error:
                ProductoEmpaquetado.objects.get(pk=bolsa.pk).fraccionar(1)
        assert error.value.message_dict == {
            "cantidad_a_fraccionar": ["La cantidad a fraccionar supera el stock disponible."]
        }
        assert estados()["RVA-00000004"] == "Pendiente"
        assert dict(bolsa.lotes.values_list("fecha_expiracion", "cant_unidades")) == {
            date(2026, 11, 13): Decimal("1")
        }

    def test_un_lote_apartado_por_una_orden_de_mercado_pago(
        self, datos, pasarela, django_capture_on_commit_callbacks
    ):
        """[CP-953]"""
        with freeze_time(en_hora(2026, 11, 10, 10)):
            with django_capture_on_commit_callbacks(execute=True):
                orden = OrdenPago.crear(datos.cajero, [("LAT004", Decimal("10"))], "")
                cancelar_reservas_obsoletas(date(2026, 11, 10))
            assert estados() == PENDIENTES

            with django_capture_on_commit_callbacks(execute=True):
                orden.terminar(OrdenPago.Estado.CANCELADA)
            assert estados() == PENDIENTES

            with django_capture_on_commit_callbacks(execute=True):
                otra = OrdenPago.crear(datos.cajero, [("LAT004", Decimal("10"))], "")
                otra.aprobar()
        assert estados() == PENDIENTES

    def test_la_tarea_diaria(self, datos, django_capture_on_commit_callbacks):
        """[CP-954] pasos 1 y 2"""
        with django_capture_on_commit_callbacks(execute=True), sin_avisos():
            revisar_descuentos(fecha=date(2026, 11, 12))
        assert estados() == dict(PENDIENTES, **{"RVA-00000001": "Anulada"})

        with django_capture_on_commit_callbacks(execute=True), sin_avisos():
            revisar_descuentos(fecha=date(2026, 11, 13))
        assert estados() == {
            "RVA-00000001": "Anulada",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Pendiente",
        }

    def test_la_tarea_diaria_y_una_orden_pendiente(
        self, datos, pasarela, django_capture_on_commit_callbacks
    ):
        """[CP-954] paso 3"""
        with freeze_time(en_hora(2026, 11, 10, 23, 58)):
            OrdenPago.crear(datos.cajero, [("LAT004", Decimal("10"))], "")

        with freeze_time(en_hora(2026, 11, 11, 0, 0)):
            with django_capture_on_commit_callbacks(execute=True), sin_avisos():
                revisar_descuentos(fecha=date(2026, 11, 11))

        assert OrdenPago.objects.get().estado == OrdenPago.Estado.PENDIENTE
        assert estados()["RVA-00000002"] == "Pendiente"

    def test_la_venta_de_un_fraccionado_que_termina_un_lote(
        self, datos, datos_paquete, django_capture_on_commit_callbacks
    ):
        """[CP-950] pasos 2 y 3"""
        bolsa = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                cant_paquete=Decimal("25"),
                es_expirable=True,
                es_fraccionable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("0"),
            )
        )
        suelto = bolsa.producto_fraccionado
        type(suelto).objects.filter(pk=suelto.pk).update(cant_stock=Decimal("100"))
        suelto.refresh_from_db()
        with sin_avisos():
            vto_suelto = DescPorExpiracion.crear("Vto cemento suelto", 40, 5, suelto)
            vto_suelto.producto.cargar_lotes(
                [(Decimal("37.5"), date(2026, 11, 12)), (Decimal("62.5"), date(2026, 12, 30))],
                fecha=date(2026, 11, 10),
            )
        guardar_reserva(5, datos.carlos, [(suelto, vto_suelto, "20.5", date(2026, 11, 12))])

        with freeze_time(en_hora(2026, 11, 10, 10)):
            with django_capture_on_commit_callbacks(execute=True):
                vender(datos.cajero, [("CEM001F", Decimal("30"))], en_hora(2026, 11, 10, 10))
            assert estados()["RVA-00000005"] == "Pendiente"
            assert dict(suelto.lotes.values_list("fecha_expiracion", "cant_unidades")) == {
                date(2026, 11, 12): Decimal("20.5"),
                date(2026, 12, 30): Decimal("49.5"),
            }

            with django_capture_on_commit_callbacks(execute=True):
                vender(datos.cajero, [("CEM001F", Decimal("7.5"))], en_hora(2026, 11, 10, 10, 5))
        assert estados()["RVA-00000005"] == "Pendiente"
        assert dict(suelto.lotes.values_list("fecha_expiracion", "cant_unidades")) == {
            date(2026, 11, 12): Decimal("20.5"),
            date(2026, 12, 30): Decimal("42"),
        }

    def test_los_lotes_vencidos_que_quita_una_venta(
        self, datos, django_capture_on_commit_callbacks
    ):
        """[CP-964]"""
        with freeze_time(en_hora(2026, 11, 13, 10)):
            with django_capture_on_commit_callbacks(execute=True):
                Venta.armar([("LAT004", Decimal("1"))], fecha=date(2026, 11, 13))

        # Las tres vencieron el 12/11 a las 09:00: armar las cancela primero.
        assert estados() == {
            "RVA-00000001": "Anulada",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Anulada",
        }
        assert date(2026, 11, 12) not in dict(
            datos.vencimiento.producto.lotes.values_list("fecha_expiracion", "cant_unidades")
        )

    def test_revisar_dos_veces_no_repite_la_cancelacion(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-960] pasos 4 y 5"""
        with django_capture_on_commit_callbacks(execute=True):
            cancelar_reservas_obsoletas(date(2026, 11, 12))
        with django_capture_on_commit_callbacks(execute=True):
            assert cancelar_reservas_obsoletas(date(2026, 11, 12)) == []

        assert len(cancelaciones(anuncios)) == 1
        assert len(mail.outbox) == 1

    @pytest.mark.parametrize("estado", ["Anulada", "Confirmada"])
    def test_una_reserva_anulada_o_confirmada(
        self, datos, anuncios, django_capture_on_commit_callbacks, estado
    ):
        """[CP-960] pasos 1 y 2"""
        Reserva.objects.filter(pk=datos.primera.pk).update(
            estado=estado, fecha_hora_finalizacion=F("fecha_hora_reservado")
        )

        with django_capture_on_commit_callbacks(execute=True):
            assert cancelar_reservas_obsoletas(date(2026, 11, 12)) == []

        assert estados()["RVA-00000001"] == estado
        assert cancelaciones(anuncios) == []
        assert mail.outbox == []


@pytest.mark.django_db(transaction=True)
class TestCancelacionSimultanea:
    def test_la_revision_espera_a_una_cancelacion_en_curso(self, datos, anuncios):
        """[CP-960] paso 3"""
        with freeze_time(en_hora(2026, 11, 10, 10)), transaction.atomic():
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
            hilo, salida = en_otra_conexion(lambda: cancelar_reservas_obsoletas(date(2026, 11, 12)))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert salida.get("resultado") == []
        assert estados()["RVA-00000001"] == "Anulada"
        assert cancelaciones(anuncios) == []
        assert mail.outbox == []


# ############################################################################
# 21. EL CORREO DE LA CANCELACIÓN — CU-126 paso 3 y excepción 3, D-499, D-500
# ############################################################################


@pytest.mark.django_db
class TestCorreoDeLaCancelacion:
    def test_el_correo_de_la_cancelacion_automatica(
        self, datos, django_capture_on_commit_callbacks
    ):
        """[CP-956]"""
        with django_capture_on_commit_callbacks(execute=False) as pendientes:
            cancelar_reservas_obsoletas(date(2026, 11, 12))
            assert mail.outbox == []
        for pendiente in pendientes:
            pendiente()

        [correo] = mail.outbox
        assert correo.to == ["carlos.benitez@correo.com"]
        assert correo.subject == ASUNTO
        assert correo.body.strip() == CUERPO_AUTO
        assert not any("razon" in campo.name for campo in Reserva._meta.get_fields())

    def test_si_la_operacion_se_deshace_no_hay_correo(
        self, datos, django_capture_on_commit_callbacks
    ):
        """[CP-956] paso 2"""
        with django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(RuntimeError), transaction.atomic():
                cancelar_reservas_obsoletas(date(2026, 11, 12))
                raise RuntimeError("la operación se deshace")

        assert estados() == PENDIENTES
        assert mail.outbox == []

    def test_falla_del_correo_de_la_cancelacion_automatica(
        self, datos, anuncios, correo_que_falla, django_capture_on_commit_callbacks
    ):
        """[CP-957]"""
        with django_capture_on_commit_callbacks(execute=True):
            cancelar_reservas_obsoletas(date(2026, 11, 12))

        assert estados()["RVA-00000001"] == "Anulada"
        assert len(cancelaciones(anuncios)) == 1
        assert [a for a in anuncios if a["operacion"] == "Correo no enviado"] == [AVISO_FALLA]


# ############################################################################
# 14 (PANTALLAS). EL CORREO DE LA CANCELACIÓN DE UNA RESERVA — CU-81 paso 5, D-499
# ############################################################################


@pytest.mark.django_db
class TestCorreoDeLaCancelacionAMano:
    def cancelar(self, navegador, reserva):
        return navegador.post(
            reverse("ventas:aplicar_cancelacion_reserva", args=[reserva.pk]),
            HTTP_HX_REQUEST="true",
        )

    def test_cancelar_una_reserva_envia_el_correo(
        self, navegador, datos, django_capture_on_commit_callbacks
    ):
        """[CP-800] paso 4"""
        with (
            freeze_time(en_hora(2026, 11, 10, 10)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            respuesta = self.cancelar(navegador, datos.primera)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert estados()["RVA-00000001"] == "Anulada"
        [correo] = mail.outbox
        assert correo.to == ["carlos.benitez@correo.com"]
        assert correo.subject == ASUNTO
        assert correo.body.strip() == CUERPO_MANUAL

    def test_falla_del_correo_de_la_cancelacion_a_mano(
        self, navegador, datos, anuncios, correo_que_falla, django_capture_on_commit_callbacks
    ):
        """[CP-959]"""
        with freeze_time(en_hora(2026, 11, 10, 10)):
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = self.cancelar(navegador, datos.primera)
            recargada = navegador.get(reverse("ventas:ventas"), {"pestana": "reservas"})

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert estados()["RVA-00000001"] == "Anulada"
        assert [a for a in anuncios if a["operacion"] == "Correo no enviado"] == [AVISO_FALLA]
        assert "reserva rva-00000001 cancelada con éxito." in recargada.content.decode().lower()


# ############################################################################
# 25. LAS UNIDADES RESERVADAS Y EL VENCIMIENTO DE LAS RESERVAS — D-928 a D-935
# ############################################################################

VENCIDA = (
    "Hola Carlos:\n\nTu reserva {} fue cancelada porque pasaron 48 horas sin que se "
    "confirmara.\n\n-Gama"
)


def reservadas(datos, ahora):
    """Las unidades reservadas de TOR001 y de LAT004 en ese momento."""
    return (
        servicios.unidades_reservadas(datos.tornillos, ahora=ahora),
        servicios.unidades_reservadas(datos.latex, ahora=ahora),
    )


def vencidas(anuncios):
    """Los detalles de los anuncios de las cancelaciones, en orden."""
    return [(a["detalle"], a["usuario"], a["exito"]) for a in cancelaciones(anuncios)]


def correos():
    return [(correo.subject, correo.body, correo.to) for correo in mail.outbox]


def correo_de(codigo):
    return (
        f"Cancelación de reserva {codigo}",
        VENCIDA.format(codigo),
        ["carlos.benitez@correo.com"],
    )


TRES = ["RVA-00000001", "RVA-00000002", "RVA-00000003"]


@pytest.mark.django_db
class TestUnidadesReservadas:
    def test_las_unidades_reservadas_de_un_producto(self, datos):
        """[CP-1660]"""
        diez = en_hora(2026, 11, 10, 10)
        assert reservadas(datos, diez) == (Decimal("2"), Decimal("17"))

        with freeze_time(diez):
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
        Reserva.objects.filter(pk=datos.tercera.pk).update(
            estado=Reserva.Estado.CONFIRMADA, fecha_hora_finalizacion=F("fecha_hora_reservado")
        )
        assert reservadas(datos, diez) == (Decimal("0"), Decimal("15"))

        datos.tornillos.refresh_from_db()
        datos.latex.refresh_from_db()
        assert (datos.tornillos.cant_stock, datos.latex.cant_stock) == (
            Decimal("30"),
            Decimal("60"),
        )

    def test_una_reserva_vencida_no_cuenta(self, datos):
        """[CP-1661]"""
        assert reservadas(datos, en_hora(2026, 11, 12, 8, 59)) == (Decimal("2"), Decimal("17"))
        assert reservadas(datos, en_hora(2026, 11, 12, 9)) == (Decimal("0"), Decimal("0"))
        assert estados() == PENDIENTES

    def test_una_reserva_con_un_cobro_en_curso_sigue_reservada(self, datos, pasarela):
        """[CP-1662]"""
        diez = en_hora(2026, 11, 10, 10)
        with freeze_time(diez):
            orden = OrdenPago.crear_de_reserva(
                datos.cajero, Reserva.objects.get(pk=datos.primera.pk)
            )
        datos.tornillos.refresh_from_db()
        assert datos.tornillos.cant_stock == Decimal("30")
        assert servicios.unidades_reservadas(datos.tornillos, ahora=diez) == Decimal("2")
        # La orden de una reserva no suma nada en cobro.
        assert servicios.unidades_en_cobro(datos.tornillos) == Decimal("0")

        with freeze_time(diez):
            orden.terminar(OrdenPago.Estado.CANCELADA)
        datos.tornillos.refresh_from_db()
        assert datos.tornillos.cant_stock == Decimal("30")
        assert servicios.unidades_reservadas(datos.tornillos, ahora=diez) == Decimal("2")

    def test_las_unidades_reservadas_de_cada_lote(self, datos):
        """[CP-1663]"""
        diez = en_hora(2026, 11, 10, 10)
        assert servicios.unidades_reservadas_por_lote(datos.latex, ahora=diez) == {
            date(2026, 11, 12): Decimal("10"),
            date(2026, 11, 15): Decimal("7"),
        }
        assert servicios.unidades_reservadas_por_lote(datos.tornillos, ahora=diez) == {}
        assert (
            servicios.unidades_reservadas_por_lote(datos.latex, ahora=en_hora(2026, 11, 12, 9))
            == {}
        )


@pytest.mark.django_db
class TestCancelarLasReservasVencidas:
    def test_cancelar_las_reservas_vencidas(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1664]"""
        items = {
            reserva.pk: list(reserva.items.order_by("pk").values())
            for reserva in (datos.primera, datos.segunda, datos.tercera)
        }
        importes_antes = {
            r.pk: (r.subtotal, r.descuento_total, r.precio_total) for r in Reserva.objects.all()
        }

        with django_capture_on_commit_callbacks(execute=True):
            assert servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 8, 59)) == []
        assert estados() == PENDIENTES
        assert cancelaciones(anuncios) == []
        assert mail.outbox == []

        with (
            django_capture_on_commit_callbacks(execute=True),
            freeze_time(en_hora(2026, 11, 12, 9)),
        ):
            canceladas = servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 9))

        assert sorted(r.cod_reserva for r in canceladas) == TRES
        assert estados() == {codigo: "Anulada" for codigo in TRES}
        assert {r.fecha_hora_finalizacion for r in Reserva.objects.all()} == {
            en_hora(2026, 11, 12, 9)
        }
        for reserva in Reserva.objects.all():
            assert list(reserva.items.order_by("pk").values()) == items[reserva.pk]
            assert (
                reserva.subtotal,
                reserva.descuento_total,
                reserva.precio_total,
            ) == importes_antes[reserva.pk]
        assert vencidas(anuncios) == [
            (f"{codigo} (pasaron 48 horas)", None, True) for codigo in TRES
        ]
        assert sorted(correos()) == [correo_de(codigo) for codigo in TRES]
        datos.tornillos.refresh_from_db()
        datos.latex.refresh_from_db()
        assert (datos.tornillos.cant_stock, datos.latex.cant_stock) == (
            Decimal("30"),
            Decimal("60"),
        )

    def test_dentro_de_una_operacion_que_se_deshace(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1664] paso 3"""
        with django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(RuntimeError), transaction.atomic():
                servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 9))
                raise RuntimeError("la operación se deshace")

        assert estados() == PENDIENTES
        assert mail.outbox == []

    def test_una_reserva_anulada_o_confirmada_no_se_cancela(
        self, datos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1665]"""
        with freeze_time(en_hora(2026, 11, 10, 10)):
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
        Reserva.objects.filter(pk=datos.tercera.pk).update(
            estado=Reserva.Estado.CONFIRMADA, fecha_hora_finalizacion=F("fecha_hora_reservado")
        )

        with django_capture_on_commit_callbacks(execute=True):
            canceladas = servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 9))
        assert [r.cod_reserva for r in canceladas] == ["RVA-00000002"]
        assert estados() == {
            "RVA-00000001": "Anulada",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Confirmada",
        }
        assert vencidas(anuncios) == [("RVA-00000002 (pasaron 48 horas)", None, True)]
        assert correos() == [correo_de("RVA-00000002")]

        anuncios.clear()
        mail.outbox.clear()
        with django_capture_on_commit_callbacks(execute=True):
            assert servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 10)) == []
        assert cancelaciones(anuncios) == []
        assert mail.outbox == []

    def test_una_reserva_vencida_con_un_cobro_en_curso(
        self, datos, anuncios, pasarela, django_capture_on_commit_callbacks
    ):
        """[CP-1666]"""
        with freeze_time(en_hora(2026, 11, 12, 8, 58)):
            orden = OrdenPago.crear_de_reserva(
                datos.cajero, Reserva.objects.get(pk=datos.tercera.pk)
            )

        with django_capture_on_commit_callbacks(execute=True):
            servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 9))
        assert estados() == {
            "RVA-00000001": "Anulada",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Pendiente",
        }
        assert [d for d, *_ in vencidas(anuncios)] == [
            "RVA-00000001 (pasaron 48 horas)",
            "RVA-00000002 (pasaron 48 horas)",
        ]

        with freeze_time(en_hora(2026, 11, 12, 9, 1)):
            orden.terminar(OrdenPago.Estado.CANCELADA)
        anuncios.clear()
        mail.outbox.clear()
        with django_capture_on_commit_callbacks(execute=True):
            canceladas = servicios.cancelar_reservas_vencidas(en_hora(2026, 11, 12, 9, 1))
        assert [r.cod_reserva for r in canceladas] == ["RVA-00000003"]
        assert vencidas(anuncios) == [("RVA-00000003 (pasaron 48 horas)", None, True)]
        assert correos() == [correo_de("RVA-00000003")]

    def test_la_tarea_de_cada_hora(
        self, datos, anuncios, settings, django_capture_on_commit_callbacks
    ):
        """[CP-1668]"""
        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.ventas.tasks.cancelar_reservas_vencidas"
        ]
        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(minute=0)

        with (
            freeze_time(en_hora(2026, 11, 12, 9)),
            django_capture_on_commit_callbacks(execute=True),
        ):
            tasks.cancelar_reservas_vencidas()
        assert estados() == {codigo: "Anulada" for codigo in TRES}
        assert len(vencidas(anuncios)) == 3
        assert len(mail.outbox) == 3


@pytest.mark.django_db(transaction=True)
class TestCancelacionPorVencimientoSimultanea:
    def test_la_cancelacion_espera_a_una_confirmacion_en_curso(self, datos, anuncios):
        """[CP-1667]"""
        nueve = en_hora(2026, 11, 12, 9)
        # La confirmación, un minuto antes de que la reserva venza.
        with freeze_time(en_hora(2026, 11, 12, 8, 59)):
            with transaction.atomic():
                Reserva.objects.get(pk=datos.tercera.pk).confirmar(datos.cajero, "Efectivo")
                hilo, salida = en_otra_conexion(lambda: servicios.cancelar_reservas_vencidas(nueve))
                hilo.join(timeout=2)
                esperaba = hilo.is_alive()
            hilo.join(timeout=30)

        assert esperaba
        # RVA-00000001 la canceló la confirmación: la venta revisa las reservas y
        # el plazo Verano ya terminó.
        assert [r.cod_reserva for r in salida.get("resultado", [])] == ["RVA-00000002"]
        assert estados() == {
            "RVA-00000001": "Anulada",
            "RVA-00000002": "Anulada",
            "RVA-00000003": "Confirmada",
        }
        assert [d for d, *_ in vencidas(anuncios)] == [
            'RVA-00000001 (el descuento "Verano" dejó de estar vigente)',
            "RVA-00000002 (pasaron 48 horas)",
        ]
