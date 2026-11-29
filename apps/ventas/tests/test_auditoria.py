"""
Pruebas de los logs de auditoría de ventas (paso 2c de auditoría) — Gestión Gama.

Cada operación de ventas se hace por su pantalla (o por su tarea, si es del
sistema), como en las pruebas de cada pantalla, y se verifica su log: el tipo,
la operación, el módulo, el usuario y las instancias anterior y posterior.
Usan las mismas ayudas que las pruebas de cada pantalla. El reloj, fijo;
Mercado Pago, con la pasarela simulada.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1152 a D-1158
(docs/Auditoria/pruebas/PRUEBAS_auditoria_ventas_clientes.md), con D-1136 a
D-1151.
"""

import logging
from datetime import date, datetime
from decimal import Decimal

import pytest
from django.test import Client
from django.utils import timezone
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.inventario.tests import test_vistas_lotes as lotes
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas import tasks
from apps.ventas.models import ItemReserva, OrdenPago, Reserva, Venta

from . import test_mercadopago as mp
from . import test_vistas_anular as anular
from . import test_vistas_cancelar_reserva as cancelar
from . import test_vistas_cobro as cobro
from . import test_vistas_cobro_reserva as cobro_reserva
from . import test_vistas_confirmar_reserva as confirmar_reserva
from . import test_vistas_mercadopago as vistas_mp
from . import test_vistas_registro as registro
from .conftest import datos_item, datos_reserva, sin_avisos_de_promocion, vender
from .test_mercadopago import mercado_pago  # noqa: F401 (fixture)

pytestmark = pytest.mark.django_db

AHORA = "2026-11-22 10:00:00-03:00"
SISTEMA = "Sistema"


# ---------------------------------------------------------------------------- ayudas


def logs(operacion=None):
    """Los logs (de la operación, si se indica), en el orden en que se registraron."""
    todos = LogAuditoria.objects.order_by("pk")
    return list(todos if operacion is None else todos.filter(operacion=operacion))


def el_log(operacion):
    """El único log de la operación."""
    [log] = logs(operacion)
    return log


def de_la_gerente(log, gerente, tipo):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Ventas",
        gerente,
        "Gabriela Gómez",
    )


def del_sistema(log, tipo):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Ventas",
        None,
        SISTEMA,
    )


def en_hora(anio, mes, dia, hora, minuto=0):
    return timezone.make_aware(datetime(anio, mes, dia, hora, minuto))


def lote(vence, unidades):
    return {"cant_unidades": unidades, "fecha_expiracion": vence}


def guardar_reserva(numero, cliente, renglones, reservado):
    """
    Guarda en la base la reserva pendiente RVA-<numero> del cliente, hecha en
    ese momento: cada renglón es (producto, cantidad, descuento, porcentaje,
    vencimiento del lote o None), al precio de venta del producto.
    """
    reserva = Reserva.objects.create(
        **datos_reserva(
            cliente,
            cod_reserva=f"RVA-{numero:08d}",
            fecha_hora_reservado=reservado,
            subtotal=Decimal("0"),
            descuento_total=Decimal("0"),
            precio_total=Decimal("0"),
        )
    )
    subtotal = monto_total = Decimal("0")
    for producto, cantidad, descuento, porcentaje, vence in renglones:
        sub_total = producto.precio_venta * cantidad
        monto = (sub_total * porcentaje / 100).quantize(Decimal("0.01"))
        ItemReserva.objects.create(
            reserva=reserva,
            **datos_item(
                producto,
                descuento=descuento,
                cantidad=cantidad,
                precio_unit=producto.precio_venta,
                porcentaje_desc=porcentaje,
                sub_total=sub_total,
                descuento_monto=monto,
                precio_total=sub_total - monto,
                fecha_expiracion_lote=vence,
            ),
        )
        subtotal += sub_total
        monto_total += monto
    Reserva.objects.filter(pk=reserva.pk).update(
        subtotal=subtotal, descuento_total=monto_total, precio_total=subtotal - monto_total
    )
    reserva.refresh_from_db()
    return reserva


def falla_el_log(monkeypatch, cuando):
    """Guardar un log falla si cumple la condición; los demás se guardan."""
    guardar = LogAuditoria.save

    def save(log, *args, **kwargs):
        if cuando(log):
            raise RuntimeError("no se pudo guardar el log")
        return guardar(log, *args, **kwargs)

    monkeypatch.setattr(LogAuditoria, "save", save)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


def fallidos(anuncios, operaciones):
    """Los anuncios de esas operaciones como fallidas, con lo que falló."""
    return [
        (a["operacion"], a["error"])
        for a in anuncios
        if a["operacion"] in operaciones and not a["exito"]
    ]


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def pasarela(settings):
    """La pasarela simulada, con la clave secreta del webhook y el plazo de 5 minutos."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = cobro.SECRETO
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def navegador(client, gerente, reloj):
    """El navegador con la sesión de la gerente, iniciada a la hora del reloj."""
    client.force_login(gerente)
    return client


@pytest.fixture
def productos(datos_paquete, reloj):
    """
    TOR001 "Tornillo 6 mm" (stock 40, umbral 10, venta 2240,00) y LAT001
    "Latex interior 4 L", expirable, stock 40: un lote de 15 que vence el
    25/11/2026 y uno de 25 que vence el 15/01/2027, con "Liquidación látex"
    (30 %, 5 días), que se aplica al lote del 25/11.
    """
    tornillo = ProductoEmpaquetado.crear(**datos_paquete)
    latex = ProductoEmpaquetado.crear(
        **dict(datos_paquete, nombre="Latex interior 4 L", cod_producto="LAT001", es_expirable=True)
    )
    latex.cargar_lotes([(Decimal("15"), date(2026, 11, 25)), (Decimal("25"), date(2027, 1, 15))])
    with sin_avisos_de_promocion():
        DescPorExpiracion.crear("Liquidación látex", 30, 5, latex)
    return tornillo, latex


@pytest.fixture
def reservada(cliente, productos):
    """
    La reserva pendiente RVA-00000001 de Juan Pérez (21/11 18:00): 10 de TOR001
    y 2 de LAT001, sin descuento.
    """
    tornillo, latex = productos
    return guardar_reserva(
        1,
        cliente,
        [(tornillo, Decimal("10"), None, 0, None), (latex, Decimal("2"), None, 0, None)],
        en_hora(2026, 11, 21, 18),
    )


# ############################################################################
# 1. LAS VENTAS — D-1152 a D-1154, D-1156
# ############################################################################


class TestLasVentas:
    def test_el_registro_de_una_venta_en_efectivo(self, navegador, gerente, productos):
        """[CP-2080]"""
        cargada = registro.cargar(navegador, ("TOR001", "5"), ("LAT001", "18"))
        registro.cobrar(navegador, registro.confirmar(navegador, cargada))

        log = el_log("Registro de venta")
        assert de_la_gerente(log, gerente, "Alta")
        # Antes no había venta: solo los productos, como estaban.
        assert set(log.instancia_anterior) == {"producto", "producto 2"}
        despues = log.instancia_posterior
        venta = despues["venta"]
        assert (venta["cod_venta"], venta["usuario"], venta["metodo_de_pago"]) == (
            "VTA-00000001",
            "Gabriela Gómez",
            "Efectivo",
        )
        assert (venta["estado"], venta["precio_total"]) == ("Exitosa", "41440.00")
        assert venta["clave_cobro"] == "(dato protegido)"
        # LAT001, en dos items: el lote con descuento y el resto.
        assert sorted(
            (item["cod_producto"], item["cantidad"], item["porcentaje_desc"])
            for item in venta["items"]
        ) == [("LAT001", "15.00", 30), ("LAT001", "3.00", 0), ("TOR001", "5.00", 0)]
        # Cada item, sin repetir el código de su venta.
        assert all("venta" not in item for item in venta["items"])
        # Los productos vendidos, afectados: su identificación y lo que cambió.
        antes = log_antes_de_los_productos(log)
        assert antes == {
            "producto": {
                "cod_producto": "TOR001",
                "nombre": "Tornillo 6 mm",
                "cant_stock": "40.00",
            },
            "producto 2": {
                "cod_producto": "LAT001",
                "nombre": "Latex interior 4 L",
                "cant_stock": "40.00",
                "lotes": [lote("2026-11-25", "15.00"), lote("2027-01-15", "25.00")],
            },
        }
        assert despues["producto"] == {
            "cod_producto": "TOR001",
            "nombre": "Tornillo 6 mm",
            "cant_stock": "35.00",
        }
        assert despues["producto 2"] == {
            "cod_producto": "LAT001",
            "nombre": "Latex interior 4 L",
            "cant_stock": "22.00",
            "lotes": [lote("2027-01-15", "22.00")],
        }

    def test_el_registro_de_una_venta_con_mercado_pago(
        self, navegador, gerente, productos, pasarela
    ):
        """[CP-2081]"""
        cargada = registro.cargar(navegador, ("TOR001", "5"), ("LAT001", "18"))
        cobro.confirmar_con_mercado_pago(navegador, cargada)
        # Paso 1: la orden no deja log.
        assert logs() == []

        # Paso 2: otra operación cambia el stock mientras se espera el pago.
        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("50"))

        cobro.avisar(OrdenPago.objects.get().clave_cobro, "aprobado")

        [log] = logs()
        assert log.operacion == "Registro de venta"
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_posterior["venta"]["metodo_de_pago"] == "Mercado Pago"
        # El stock que había al aprobarse el pago y el que quedó después.
        antes = log_antes_de_los_productos(log)
        assert antes["producto"]["cant_stock"] == "50.00"
        assert log.instancia_posterior["producto"]["cant_stock"] == "45.00"
        assert antes["producto 2"]["cant_stock"] == "40.00"
        assert antes["producto 2"]["lotes"] == [
            lote("2026-11-25", "15.00"),
            lote("2027-01-15", "25.00"),
        ]
        assert log.instancia_posterior["producto 2"]["cant_stock"] == "22.00"
        assert log.instancia_posterior["producto 2"]["lotes"] == [lote("2027-01-15", "22.00")]
        assert "producto 3" not in log.instancia_posterior

    def test_la_orden_que_no_se_concreta_no_deja_log(self, navegador, productos, pasarela, reloj):
        """[CP-2082]"""

        def esperar_el_pago():
            cargada = registro.cargar(navegador, ("TOR001", "5"))
            cobro.confirmar_con_mercado_pago(navegador, cargada)
            return OrdenPago.objects.get(estado=OrdenPago.Estado.PENDIENTE).clave_cobro

        # Paso 1: rechazada.
        cobro.avisar(esperar_el_pago(), "rechazado")
        assert registro.stock("TOR001") == 40
        # Paso 2: cancelada por el cajero.
        cobro.pedir(navegador, "cancelar_cobro", orden=esperar_el_pago())
        assert registro.stock("TOR001") == 40
        # Paso 3: vencida, por la tarea.
        esperar_el_pago()
        reloj.tick(6 * 60)
        tasks.vencer_ordenes_de_pago()
        assert registro.stock("TOR001") == 40

        assert logs() == []

    def test_la_anulacion_de_una_venta(self, navegador, gerente, productos):
        """[CP-2083]"""
        venta = vender(
            gerente,
            [("TOR001", Decimal("5")), ("LAT001", Decimal("18"))],
            timezone.now(),
        )
        anular.aplicar(
            navegador, venta.pk, "Mercadería defectuosa", "Tornillos con la rosca dañada"
        )

        log = el_log("Anulación de venta")
        assert de_la_gerente(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["venta"]["estado"], antes["venta"]["razon_anulacion"]) == ("Exitosa", None)
        assert antes["venta"]["notas_anulacion"] is None
        assert (despues["venta"]["estado"], despues["venta"]["razon_anulacion"]) == (
            "Anulada",
            "Mercadería defectuosa",
        )
        assert despues["venta"]["notas_anulacion"] == "Tornillos con la rosca dañada"
        assert despues["venta"]["fecha_hora_anulacion"] == "2026-11-22T10:00:00-03:00"
        assert despues["venta"]["perdida_anulacion"] == "23000.00"
        # La anulación no devuelve el stock: ningún producto afectado.
        assert set(antes) == set(despues) == {"venta"}


def log_antes_de_los_productos(log):
    """Los productos afectados de la instancia anterior de un log."""
    return {clave: valor for clave, valor in log.instancia_anterior.items() if "producto" in clave}


class TestElPagoSinRegistrar:
    def test_deja_su_log(self, ana, datos_paquete, mercado_pago):  # noqa: F811
        """[CP-2320] (D-1325, en PRUEBAS_ventas_modelos.md)"""
        mp.crea(mercado_pago, mp.ORD, monto="627.20")
        with freeze_time(cobro.momento(27, 23, 58)) as reloj_del_caso:
            navegador_de_ana = Client()
            navegador_de_ana.force_login(ana)
            latex = vistas_mp.latex_con_lote_por_vencer(datos_paquete)
            vistas_mp.esperar_el_pago(navegador_de_ana, ("LAT001", "4"))
            # Paso 1: ningún log.
            assert logs() == []

            # Paso 2.
            reloj_del_caso.move_to(cobro.momento(28, 0, 0))
            ProductoEmpaquetado.objects.get(pk=latex.pk).quitar_lotes_vencidos(
                fecha=date(2026, 10, 28)
            )
            reloj_del_caso.move_to(cobro.momento(28, 0, 1))
            mp.consulta(mercado_pago, mp.ORD, mp.pagada(OrdenPago.objects.get(), mp.ORD))
            assert vistas_mp.aviso_mp(mp.ORD).status_code == 200

        [log] = logs()
        assert log.operacion == "Pago sin registrar"
        assert (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
            "Modificación",
            "Ventas",
            ana,
            "Ana López",
        )
        assert log.instancia_anterior["orden"]["estado"] == "Pendiente"
        despues = log.instancia_posterior["orden"]
        assert despues["estado"] == "Sin registrar"
        assert despues["id_mercadopago"] == mp.ORD
        assert despues["precio_total"] == "627.20"
        assert despues["motivo"].startswith("No hay stock suficiente para registrar la venta.")
        assert logs("Registro de venta") == []


# ############################################################################
# 2. LAS RESERVAS — D-1153, D-1155, D-1156, D-1157
# ############################################################################


class TestLasReservas:
    def test_la_confirmacion_de_una_reserva_en_efectivo(self, navegador, gerente, reservada):
        """[CP-2084]"""
        confirmar_reserva.enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            reservada.pk,
            metodo_de_pago="Efectivo",
            cobro_efectuado="on",
        )

        confirmacion = el_log("Confirmación de reserva")
        assert de_la_gerente(confirmacion, gerente, "Modificación")
        antes = confirmacion.instancia_anterior["reserva"]
        despues = confirmacion.instancia_posterior["reserva"]
        assert (antes["cod_reserva"], antes["estado"], antes["fecha_hora_finalizacion"]) == (
            "RVA-00000001",
            "Pendiente",
            None,
        )
        assert [(item["cod_producto"], item["cantidad"]) for item in antes["items"]] == [
            ("TOR001", "10.00"),
            ("LAT001", "2.00"),
        ]
        assert (despues["estado"], despues["fecha_hora_finalizacion"]) == (
            "Confirmada",
            "2026-11-22T10:00:00-03:00",
        )

        venta = el_log("Registro de venta")
        assert de_la_gerente(venta, gerente, "Alta")
        assert venta.pk > confirmacion.pk
        registrada = venta.instancia_posterior["venta"]
        assert (registrada["cliente"], registrada["reserva"]) == ("Pérez, Juan", "RVA-00000001")
        assert [(item["cod_producto"], item["cantidad"]) for item in registrada["items"]] == [
            ("TOR001", "10.00"),
            ("LAT001", "2.00"),
        ]
        # Los productos, en el orden de los items de la reserva.
        antes, despues = venta.instancia_anterior, venta.instancia_posterior
        assert (antes["producto"]["cod_producto"], antes["producto 2"]["cod_producto"]) == (
            "TOR001",
            "LAT001",
        )
        assert (antes["producto"]["cant_stock"], despues["producto"]["cant_stock"]) == (
            "40.00",
            "30.00",
        )
        assert (antes["producto 2"]["cant_stock"], despues["producto 2"]["cant_stock"]) == (
            "40.00",
            "38.00",
        )

    def test_la_confirmacion_de_una_reserva_con_mercado_pago(
        self, navegador, gerente, reservada, pasarela
    ):
        """[CP-2085]"""
        cobro_reserva.aceptar_con_mercado_pago(navegador, reservada)
        # Paso 1: la orden no deja log.
        assert logs() == []

        cobro.avisar(cobro_reserva.la_orden(reservada).clave_cobro, "aprobado")

        assert [log.operacion for log in logs()] == ["Confirmación de reserva", "Registro de venta"]
        confirmacion, venta = logs()
        assert de_la_gerente(confirmacion, gerente, "Modificación")
        assert confirmacion.instancia_posterior["reserva"]["estado"] == "Confirmada"
        assert de_la_gerente(venta, gerente, "Alta")
        assert venta.instancia_posterior["venta"]["metodo_de_pago"] == "Mercado Pago"
        assert venta.instancia_anterior["producto"]["cant_stock"] == "40.00"
        assert venta.instancia_posterior["producto"]["cant_stock"] == "30.00"

    def test_el_pago_de_una_reserva_fuera_de_plazo(self, navegador, reservada, pasarela, reloj):
        """[CP-2097]"""
        cobro_reserva.aceptar_con_mercado_pago(navegador, reservada)
        orden = cobro_reserva.la_orden(reservada)

        reloj.tick(6 * 60)
        cobro.avisar(orden.clave_cobro, "aprobado")

        orden.refresh_from_db()
        reservada.refresh_from_db()
        assert orden.estado == "Vencida"
        assert (registro.stock("TOR001"), registro.stock("LAT001")) == (40, 40)
        assert reservada.estado == "Pendiente"
        assert not Venta.objects.exists()
        assert logs() == []

    def test_si_falla_un_log_de_la_confirmacion_no_queda_nada(
        self, navegador, reservada, monkeypatch
    ):
        """[CP-2086]"""
        falla_el_log(monkeypatch, lambda log: log.operacion == "Registro de venta")

        confirmar_reserva.enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            reservada.pk,
            metodo_de_pago="Efectivo",
            cobro_efectuado="on",
        )

        assert logs() == []
        reservada.refresh_from_db()
        assert reservada.estado == "Pendiente"
        assert not Venta.objects.exists()
        assert registro.stock("TOR001") == 40
        pantalla = confirmar_reserva.texto(confirmar_reserva.lista_de_reservas(navegador))
        assert "no se pudo confirmar la reserva. intente nuevamente." in pantalla

    def test_la_cancelacion_de_una_reserva(self, navegador, gerente, reservada):
        """[CP-2087]"""
        cancelar.aplicar(navegador, reservada.pk)

        log = el_log("Cancelación de reserva")
        assert de_la_gerente(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["reserva"]["estado"], despues["reserva"]["estado"]) == (
            "Pendiente",
            "Anulada",
        )
        assert despues["reserva"]["fecha_hora_finalizacion"] == "2026-11-22T10:00:00-03:00"
        assert [(item["cod_producto"], item["cantidad"]) for item in antes["reserva"]["items"]] == [
            ("TOR001", "10.00"),
            ("LAT001", "2.00"),
        ]
        # Cada item, sin repetir el código de su reserva.
        assert all("reserva" not in item for item in antes["reserva"]["items"])
        assert set(antes) == set(despues) == {"reserva"}

    def test_la_confirmacion_rechazada_no_deshace_la_cancelacion(
        self, navegador, cliente, productos
    ):
        """[CP-2096]"""
        tornillo, _ = productos
        with sin_avisos_de_promocion():
            octubre = DescPorPlazo.crear([tornillo], "Octubre ferretero", 20, 1, 10, 31, 10)
        reserva = guardar_reserva(
            1, cliente, [(tornillo, Decimal("10"), octubre, 20, None)], en_hora(2026, 11, 21, 18)
        )

        confirmar_reserva.enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            reserva.pk,
            metodo_de_pago="Efectivo",
            cobro_efectuado="on",
        )

        reserva.refresh_from_db()
        assert reserva.estado == "Anulada"
        [log] = logs()
        assert log.operacion == "Cancelación automática de reserva"
        assert del_sistema(log, "Modificación")
        assert not Venta.objects.exists()
        assert registro.stock("TOR001") == 40


class TestLasCancelacionesAutomaticas:
    def test_la_cancelacion_automatica_de_las_reservas(
        self, navegador, gerente, cliente, datos_paquete
    ):
        """[CP-2088]"""
        tornillo = ProductoEmpaquetado.crear(**datos_paquete)
        latex = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Latex interior 4 L",
                cod_producto="LAT001",
                es_expirable=True,
            )
        )
        latex.cargar_lotes(
            [(Decimal("15"), date(2026, 11, 25)), (Decimal("25"), date(2027, 1, 15))]
        )
        liquidacion = DescPorExpiracion.crear("Liquidación látex", 30, 5, latex)
        guardar_reserva(
            1, cliente, [(tornillo, Decimal("10"), None, 0, None)], en_hora(2026, 11, 20, 9)
        )
        guardar_reserva(
            2, cliente, [(tornillo, Decimal("10"), None, 0, None)], en_hora(2026, 11, 20, 11)
        )
        guardar_reserva(
            3,
            cliente,
            [(latex, Decimal("5"), liquidacion, 30, date(2026, 11, 25))],
            en_hora(2026, 11, 22, 9),
        )

        # Paso 1: la tarea cancela la que cumplió las 48 horas.
        tasks.cancelar_reservas_vencidas()

        [log] = logs("Cancelación automática de reserva")
        assert del_sistema(log, "Modificación")
        assert log.instancia_anterior["reserva"]["cod_reserva"] == "RVA-00000001"
        assert (
            log.instancia_anterior["reserva"]["estado"],
            log.instancia_posterior["reserva"]["estado"],
        ) == ("Pendiente", "Anulada")

        # Paso 2: la modificación de los lotes quita el lote de la reserva de LAT001.
        ventana = lotes.pedir(navegador, lotes.URL_MODIFICAR, latex)
        primero, _ = lotes.identificadores(ventana)
        lotes.enviar(navegador, lotes.URL_QUITAR, latex, quitar=primero)
        lotes.agregar(navegador, latex, "15", date(2027, 1, 20))
        lotes.enviar(navegador, lotes.URL_CONFIRMAR, latex)

        modificacion = el_log("Modificación de lotes")
        assert (modificacion.usuario, modificacion.nombre_usuario) == (gerente, "Gabriela Gómez")
        assert set(modificacion.instancia_posterior) == {"producto"}
        cancelada = logs("Cancelación automática de reserva")[1]
        assert del_sistema(cancelada, "Modificación")
        assert cancelada.instancia_anterior["reserva"]["cod_reserva"] == "RVA-00000003"
        assert cancelada.instancia_posterior["reserva"]["estado"] == "Anulada"
        estados = dict(Reserva.objects.values_list("cod_reserva", "estado"))
        assert estados["RVA-00000002"] == "Pendiente"

    def test_si_el_log_de_una_cancelacion_automatica_falla_la_tarea_sigue(
        self, cliente, productos, monkeypatch, caplog
    ):
        """[CP-2089]"""
        tornillo, _ = productos
        primera = guardar_reserva(
            1, cliente, [(tornillo, Decimal("10"), None, 0, None)], en_hora(2026, 11, 20, 9)
        )
        segunda = guardar_reserva(
            2, cliente, [(tornillo, Decimal("10"), None, 0, None)], en_hora(2026, 11, 20, 9)
        )
        falla_el_log(
            monkeypatch,
            lambda log: (log.instancia_anterior or {}).get("reserva", {}).get("cod_reserva")
            == "RVA-00000001",
        )

        with caplog.at_level(logging.ERROR):
            tasks.cancelar_reservas_vencidas()

        primera.refresh_from_db()
        segunda.refresh_from_db()
        assert (primera.estado, segunda.estado) == ("Pendiente", "Anulada")
        [log] = logs("Cancelación automática de reserva")
        assert log.instancia_anterior["reserva"]["cod_reserva"] == "RVA-00000002"
        assert "RVA-00000001" in caplog.text

    def test_la_falla_de_la_tarea_se_anuncia(self, cliente, productos, monkeypatch, anuncios):
        """[CP-2133] paso 2"""
        tornillo, _ = productos
        reserva = guardar_reserva(
            1, cliente, [(tornillo, Decimal("10"), None, 0, None)], en_hora(2026, 11, 20, 9)
        )
        falla_el_log(monkeypatch, lambda log: True)

        tasks.cancelar_reservas_vencidas()

        reserva.refresh_from_db()
        assert reserva.estado == "Pendiente"
        assert fallidos(anuncios, {"Cancelación automática de reserva"}) == [
            ("Cancelación automática de reserva", "no se pudo guardar el log")
        ]
