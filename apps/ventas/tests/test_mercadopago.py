"""
Pruebas de Mercado Pago real (modelo) — Gestión Gama.

Pruebas de la conexión con Mercado Pago y de la orden de pago creada allá: el
pedido de la creación, los errores, la orden de una venta común y la de una
reserva, la falla al crearla, la revisión de su estado, el vencimiento, el pago
que no se puede registrar, el estado "Sin registrar" y el comando que crea la
sucursal y la caja.

Fuentes: CU-76 y CU-80 (secuencia alternativa 6), RNF-17 y las decisiones del
autor D-1316 a D-1329 (en el documento de pruebas del modelo de ventas).

Ninguna prueba se conecta a Mercado Pago (D-1328): `MercadoPagoSimulado`
responde a los pedidos HTTP del sistema (en el punto en que `requests` los
enviaría por la red) con las formas que documenta Mercado Pago, y guarda cada
pedido para revisar lo que se le mandó.

Los nombres nuevos se definen con estas pruebas: la configuración
`MERCADOPAGO_ACCESS_TOKEN` y `MERCADOPAGO_CAJA` (D-1327); los datos de la orden
`id_mercadopago` y `qr_mercadopago` y el estado "Sin registrar" (D-1318); en
`apps/ventas/mercadopago.py`, `crear_orden`, `consultar_orden`, `cancelar_orden`,
los errores `FallaMercadoPago` y `ClientePagando`, y `revisar_en_mercadopago`
(D-1317, D-1321); la operación "Pago sin registrar" (D-1325); y el comando
`configurar_mercadopago` (D-1326).
"""

import io
import json
import logging
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

import pytest
import requests
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from freezegun import freeze_time
from requests.adapters import HTTPAdapter

from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import OrdenPago, Reserva, Venta
from apps.ventas.servicios import unidades_en_cobro

from .conftest import en_noviembre, momento
from .test_orden_pago import productos  # noqa: F401 (fixture)

AHORA = "2026-10-27 13:30:00"  # 10:30 en la hora local (UTC-3)
API = "https://api.mercadopago.com"
TOKEN = "APP_USR-token-de-prueba"
CAJA = "GAMA001CAJA1"
ORD = "ORD01JV3AW3NFSTSTB669F41NACDX"
ORD2 = "ORD01JV3AW3NFSTSTB669F41NACDY"
ORD3 = "ORD01JV3AW3NFSTSTB669F41NACDZ"
ORD4 = "ORD01JV3AW3NFSTSTB669F41NACEA"
QR = "00020101021243650016COM.MERCADOLIBRE0201306364PRUEBA"
NO_SE_GENERO = (
    "No se pudo generar el cobro con Mercado Pago. Intente nuevamente o elija otro método de pago."
)
DOS_TORNILLOS = [("TOR001", Decimal("2"))]


# ---------------------------------------------------------------------------- Mercado Pago simulado


class MercadoPagoSimulado:
    """
    Responde a los pedidos HTTP del sistema sin salir a internet, con las
    respuestas cargadas para cada método y ruta, y guarda cada pedido. Si una
    ruta tiene varias respuestas, las da en orden y repite la última.
    """

    def __init__(self):
        self.pedidos = []
        self.respuestas = {}

    def responder(self, metodo, ruta, estado=200, cuerpo=None, falla=None):
        self.respuestas.setdefault((metodo, ruta), []).append((estado, cuerpo, falla))

    def enviar(self, request, **opciones):
        partes = urlsplit(request.url)
        cuerpo = request.body
        if isinstance(cuerpo, bytes):
            cuerpo = cuerpo.decode()
        pedido = SimpleNamespace(
            metodo=request.method,
            url=f"{partes.scheme}://{partes.netloc}{partes.path}",
            ruta=partes.path,
            consulta=parse_qs(partes.query),
            encabezados=dict(request.headers),
            cuerpo=json.loads(cuerpo) if cuerpo else None,
            tiempo_maximo=opciones.get("timeout"),
        )
        self.pedidos.append(pedido)
        # Como Mercado Pago: una orden sin el pago que se espera no se crea.
        if (request.method, partes.path) == ("POST", "/v1/orders") and not (
            pedido.cuerpo or {}
        ).get("transactions"):
            return self.respuesta(request, 400, error_mp("required_properties"))
        cola = self.respuestas.get((request.method, partes.path))
        assert cola, f"Pedido sin respuesta simulada: {request.method} {partes.path}"
        estado, contenido, falla = cola.pop(0) if len(cola) > 1 else cola[0]
        if falla is not None:
            raise falla
        return self.respuesta(request, estado, contenido)

    def respuesta(self, request, estado, contenido):
        respuesta = requests.Response()
        respuesta.status_code = estado
        respuesta._content = json.dumps(contenido if contenido is not None else {}).encode()
        respuesta.headers["Content-Type"] = "application/json"
        respuesta.url = request.url
        respuesta.request = request
        return respuesta

    def de(self, metodo, ruta):
        return [p for p in self.pedidos if (p.metodo, p.ruta) == (metodo, ruta)]


def orden_mp(id_mp, estado="created", detalle=None, referencia=None, monto="358.40", qr=QR):
    """Una orden como la devuelve Mercado Pago."""
    return {
        "id": id_mp,
        "type": "qr",
        "status": estado,
        "status_detail": detalle or estado,
        "external_reference": referencia,
        "total_amount": monto,
        "currency": "ARS",
        "type_response": {"qr_data": qr},
    }


def pagada(orden, id_mp, monto=None, referencia=None):
    """La orden pagada en Mercado Pago, con la referencia y el monto de la orden del sistema."""
    return orden_mp(
        id_mp,
        "processed",
        "accredited",
        referencia or str(orden.clave_cobro),
        monto or f"{orden.precio_total:.2f}",
    )


def error_mp(codigo):
    return {"errors": [{"code": codigo, "message": codigo}]}


def sin_conexion():
    return requests.exceptions.ConnectionError("sin conexión")


def crea(simulado, *ids, monto="358.40"):
    """Mercado Pago crea las órdenes, con estos identificadores, en orden."""
    for id_mp in ids:
        simulado.responder("POST", "/v1/orders", 201, orden_mp(id_mp, monto=monto))


def consulta(simulado, id_mp, cuerpo=None, falla=None):
    simulado.responder("GET", f"/v1/orders/{id_mp}", 200, cuerpo, falla)


def d(valor):
    return Decimal(valor)


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def en_cobro(codigo):
    return unidades_en_cobro(Producto.objects.get(cod_producto=codigo))


def leer(orden):
    return OrdenPago.objects.get(pk=orden.pk)


def de_la_operacion(anuncios, operacion):
    return [a for a in anuncios if a["operacion"] == operacion]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def mercado_pago(settings, monkeypatch):
    """
    El token de prueba y la caja configurados, la pasarela simulada y el plazo
    de 5 minutos; los pedidos a Mercado Pago los responde `MercadoPagoSimulado`.
    """
    settings.MERCADOPAGO_ACCESS_TOKEN = TOKEN
    settings.MERCADOPAGO_CAJA = CAJA
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    settings.PASARELA_SIMULADA = True
    simulado = MercadoPagoSimulado()
    monkeypatch.setattr(
        HTTPAdapter,
        "send",
        lambda adaptador, request, **opciones: simulado.enviar(request, **opciones),
    )
    return simulado


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


def sin_token(settings):
    settings.MERCADOPAGO_ACCESS_TOKEN = ""


def con_token(settings):
    settings.MERCADOPAGO_ACCESS_TOKEN = TOKEN


# ############################################################################
# 30. MERCADO PAGO REAL — D-1316 a D-1329
# ############################################################################


@pytest.mark.django_db
class TestElPedidoParaCrearLaOrden:
    def test_lo_que_se_le_manda_a_mercado_pago(
        self, cajero, productos, mercado_pago, settings, reloj
    ):
        """[CP-2296]"""
        from apps.ventas.mercadopago import crear_orden

        sin_token(settings)
        orden = OrdenPago.crear(cajero, DOS_TORNILLOS, "")
        con_token(settings)
        crea(mercado_pago, ORD)

        resultado = crear_orden(orden)

        [pedido] = mercado_pago.pedidos
        assert (pedido.metodo, pedido.url) == ("POST", f"{API}/v1/orders")
        assert pedido.encabezados["Authorization"] == f"Bearer {TOKEN}"
        assert pedido.encabezados["X-Idempotency-Key"] == str(orden.clave_cobro)
        assert pedido.tiempo_maximo == 10
        assert pedido.cuerpo["type"] == "qr"
        assert pedido.cuerpo["total_amount"] == "358.40"
        assert pedido.cuerpo["external_reference"] == str(orden.clave_cobro)
        assert pedido.cuerpo["expiration_time"] == "PT5M"
        assert pedido.cuerpo["config"]["qr"] == {
            "external_pos_id": CAJA,
            "mode": "dynamic",
        }
        assert pedido.cuerpo["transactions"] == {"payments": [{"amount": "358.40"}]}
        assert tuple(resultado) == (ORD, QR)


@pytest.mark.django_db
class TestLosErroresDeLaConexion:
    @pytest.mark.parametrize(
        "falla",
        [
            sin_conexion(),
            requests.exceptions.ReadTimeout("sin respuesta en 10 segundos"),
            None,
        ],
        ids=["sin_conexion", "tiempo_agotado", "token_invalido"],
    )
    def test_consultar(self, mercado_pago, falla):
        """[CP-2297] pasos 1 a 3"""
        from apps.ventas.mercadopago import (
            ClientePagando,
            FallaMercadoPago,
            consultar_orden,
        )

        if falla is None:
            mercado_pago.responder("GET", f"/v1/orders/{ORD}", 401, error_mp("unauthorized"))
        else:
            consulta(mercado_pago, ORD, falla=falla)

        with pytest.raises(FallaMercadoPago) as error:
            consultar_orden(ORD)
        assert not isinstance(error.value, ClientePagando)

    def test_cancelar_con_el_cliente_pagando(self, mercado_pago):
        """[CP-2297] paso 4"""
        from apps.ventas.mercadopago import ClientePagando, cancelar_orden

        mercado_pago.responder(
            "POST",
            f"/v1/orders/{ORD}/cancel",
            409,
            error_mp("instore_order_locked_error"),
        )
        with pytest.raises(ClientePagando):
            cancelar_orden(ORD)

    def test_cancelar_una_orden_ya_cancelada(self, mercado_pago):
        """[CP-2297] paso 5"""
        from apps.ventas.mercadopago import (
            ClientePagando,
            FallaMercadoPago,
            cancelar_orden,
        )

        mercado_pago.responder(
            "POST", f"/v1/orders/{ORD}/cancel", 409, error_mp("order_already_canceled")
        )
        with pytest.raises(FallaMercadoPago) as error:
            cancelar_orden(ORD)
        assert not isinstance(error.value, ClientePagando)


@pytest.mark.django_db
class TestCrearLaOrdenDeUnaVentaComun:
    def test_con_y_sin_token(self, cajero, productos, mercado_pago, settings, reloj, anuncios):
        """[CP-2298]"""
        crea(mercado_pago, ORD)

        # Paso 1: con el token.
        orden = OrdenPago.crear(cajero, DOS_TORNILLOS, "")
        orden = leer(orden)
        assert (orden.estado, orden.id_mercadopago, orden.qr_mercadopago) == (
            "Pendiente",
            ORD,
            QR,
        )
        [pedido] = mercado_pago.de("POST", "/v1/orders")
        assert pedido.cuerpo["external_reference"] == str(orden.clave_cobro)
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 2)

        # Paso 2: sin el token.
        sin_token(settings)
        otra = leer(OrdenPago.crear(cajero, DOS_TORNILLOS, ""))
        assert (otra.estado, otra.id_mercadopago, otra.qr_mercadopago) == (
            "Pendiente",
            None,
            None,
        )
        assert len(mercado_pago.pedidos) == 1
        assert anuncios == []


@pytest.mark.django_db
class TestCrearLaOrdenDeUnaReserva:
    def test_con_el_total_de_la_reserva(self, ana, reservas_de_promociones, mercado_pago):
        """[CP-2299]"""
        crea(mercado_pago, ORD, monto="3584.00")
        with freeze_time(en_noviembre(10, 10)):
            orden = OrdenPago.crear_de_reserva(ana, reservas_de_promociones.primera)

        orden = leer(orden)
        [pedido] = mercado_pago.de("POST", "/v1/orders")
        assert pedido.cuerpo["total_amount"] == "3584.00"
        assert pedido.cuerpo["external_reference"] == str(orden.clave_cobro)
        assert pedido.encabezados["X-Idempotency-Key"] == str(orden.clave_cobro)
        assert pedido.cuerpo["expiration_time"] == "PT5M"
        assert (orden.estado, orden.id_mercadopago, orden.qr_mercadopago) == (
            "Pendiente",
            ORD,
            QR,
        )
        assert orden.fecha_hora_vencimiento == en_noviembre(10, 10, 5)
        assert Reserva.objects.get(pk=reservas_de_promociones.primera.pk).estado == "Pendiente"
        assert stock("TOR001") == 30


@pytest.mark.django_db
class TestMercadoPagoFallaAlCrearLaOrden:
    @pytest.mark.parametrize(
        "respuesta",
        [
            {"falla": sin_conexion()},
            {"estado": 401, "cuerpo": error_mp("unauthorized")},
            {"estado": 404, "cuerpo": error_mp("pos_not_found")},
        ],
        ids=["sin_conexion", "token_invalido", "caja_inexistente"],
    )
    def test_la_orden_queda_cancelada(
        self, cajero, productos, mercado_pago, reloj, anuncios, respuesta
    ):
        """[CP-2300]"""
        mercado_pago.responder("POST", "/v1/orders", **respuesta)

        with pytest.raises(ValidationError) as error:
            OrdenPago.crear(cajero, DOS_TORNILLOS, "")

        assert error.value.messages == [NO_SE_GENERO]
        orden = OrdenPago.objects.get()
        assert (orden.estado, orden.id_mercadopago) == ("Cancelada", None)
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 0)
        assert not Venta.objects.exists()
        assert anuncios == []


@pytest.mark.django_db
class TestPreguntarleAMercadoPago:
    def test_segun_lo_que_responde(
        self, cajero, productos, mercado_pago, settings, reloj, anuncios, caplog
    ):
        """[CP-2301]"""
        from apps.ventas.mercadopago import revisar_en_mercadopago

        crea(mercado_pago, ORD, ORD2, ORD3, ORD4)
        a, b, c, orden_d = (OrdenPago.crear(cajero, DOS_TORNILLOS, "") for _ in range(4))
        sin_token(settings)
        orden_e = OrdenPago.crear(cajero, [("TOR001", d("1"))], "")
        con_token(settings)
        reloj.move_to(momento(27, 10, 31))

        # Paso 1: espera el pago.
        consulta(mercado_pago, ORD, orden_mp(ORD, referencia=str(a.clave_cobro)))
        revisar_en_mercadopago(leer(a))
        assert leer(a).estado == "Pendiente"
        assert not Venta.objects.exists()

        # Paso 2: pagada.
        mercado_pago.respuestas[("GET", f"/v1/orders/{ORD}")] = []
        consulta(mercado_pago, ORD, pagada(a, ORD))
        revisar_en_mercadopago(leer(a))
        aprobada = leer(a)
        assert aprobada.estado == "Aprobada"
        venta = aprobada.venta
        assert (venta.cod_venta, venta.metodo_de_pago, venta.usuario) == (
            "VTA-00000001",
            "Mercado Pago",
            cajero,
        )
        assert venta.precio_total == d("358.40")
        assert stock("TOR001") == 38
        [registro] = de_la_operacion(anuncios, "Registro de venta")
        assert (registro["usuario"], registro["detalle"], registro["exito"]) == (
            cajero,
            "Total $ 358,40 con Mercado Pago",
            True,
        )

        # Paso 3: otra vez, con la misma respuesta.
        revisar_en_mercadopago(leer(a))
        assert Venta.objects.count() == 1
        assert len(anuncios) == 1

        # Pasos 4 a 7.
        consulta(
            mercado_pago,
            ORD2,
            orden_mp(ORD2, "canceled", referencia=str(b.clave_cobro)),
        )
        consulta(mercado_pago, ORD3, orden_mp(ORD3, "expired", referencia=str(c.clave_cobro)))
        consulta(mercado_pago, ORD4, falla=sin_conexion())
        with caplog.at_level(logging.WARNING):
            revisar_en_mercadopago(leer(b))
            revisar_en_mercadopago(leer(c))
            revisar_en_mercadopago(leer(orden_d))
            pedidos_antes_de_e = len(mercado_pago.pedidos)
            revisar_en_mercadopago(leer(orden_e))
        assert leer(b).estado == "Cancelada"
        assert leer(c).estado == "Vencida"
        assert leer(orden_d).estado == "Pendiente"
        assert ORD4 in caplog.text
        assert len(mercado_pago.pedidos) == pedidos_antes_de_e
        assert leer(orden_e).estado == "Pendiente"
        assert Venta.objects.count() == 1
        assert len(anuncios) == 1


@pytest.mark.django_db
class TestPagadaConOtraReferenciaOMonto:
    def test_queda_sin_registrar(self, cajero, productos, mercado_pago, reloj, anuncios):
        """[CP-2302]"""
        from apps.ventas.mercadopago import revisar_en_mercadopago

        crea(mercado_pago, ORD, ORD2)
        a = OrdenPago.crear(cajero, DOS_TORNILLOS, "")
        b = OrdenPago.crear(cajero, DOS_TORNILLOS, "")
        consulta(
            mercado_pago,
            ORD,
            orden_mp(ORD, "processed", "accredited", "otra-referencia", "358.40"),
        )
        consulta(mercado_pago, ORD2, pagada(b, ORD2, monto="300.00"))

        revisar_en_mercadopago(leer(a))
        revisar_en_mercadopago(leer(b))

        for orden in (a, b):
            assert (leer(orden).estado, leer(orden).venta) == ("Sin registrar", None)
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert [(x["usuario"], x["detalle"], x["exito"]) for x in anuncios] == [
            (
                cajero,
                f"Orden de Mercado Pago {id_mp} por $ 358,40: "
                "El pago de Mercado Pago no coincide con la orden.",
                True,
            )
            for id_mp in (ORD, ORD2)
        ]
        assert {x["operacion"] for x in anuncios} == {"Pago sin registrar"}


@pytest.mark.django_db
class TestVencerUnaOrdenEnMercadoPago:
    def test_se_le_pregunta_antes_de_vencerla(
        self, cajero, productos, mercado_pago, settings, reloj, anuncios
    ):
        """[CP-2303]"""
        crea(mercado_pago, ORD, ORD2, ORD3)
        a, b, c = (OrdenPago.crear(cajero, DOS_TORNILLOS, "") for _ in range(3))
        sin_token(settings)
        sin_mp = OrdenPago.crear(cajero, [("TOR001", d("1"))], "")
        con_token(settings)

        consulta(mercado_pago, ORD, pagada(a, ORD))
        consulta(mercado_pago, ORD2, orden_mp(ORD2, referencia=str(b.clave_cobro)))
        mercado_pago.responder("POST", f"/v1/orders/{ORD2}/cancel", 200, orden_mp(ORD2, "canceled"))
        consulta(mercado_pago, ORD3, falla=sin_conexion())
        mercado_pago.responder("POST", f"/v1/orders/{ORD3}/cancel", falla=sin_conexion())

        reloj.move_to(momento(27, 10, 35))
        OrdenPago.vencer_pendientes()

        assert leer(a).estado == "Aprobada"
        assert leer(a).venta.cod_venta == "VTA-00000001"
        assert [x["operacion"] for x in anuncios] == ["Registro de venta"]
        assert stock("TOR001") == 38
        assert len(mercado_pago.de("POST", f"/v1/orders/{ORD2}/cancel")) == 1
        assert leer(b).estado == "Vencida"
        assert leer(c).estado == "Vencida"
        assert leer(sin_mp).estado == "Vencida"
        assert len([p for p in mercado_pago.pedidos if p.metodo == "GET"]) == 3
        assert not OrdenPago.objects.filter(estado="Pendiente").exists()


@pytest.mark.django_db
class TestElPagoSinStockParaRegistrarlo:
    def test_queda_sin_registrar_y_se_anuncia_una_vez(
        self, cajero, datos_paquete, mercado_pago, anuncios
    ):
        """[CP-2304]"""
        from apps.ventas.mercadopago import revisar_en_mercadopago

        crea(mercado_pago, ORD, monto="2688.00")
        with freeze_time(momento(27, 23, 58)) as reloj:
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Látex interior 4 L",
                    cod_producto="LAT001",
                    es_expirable=True,
                    precio_compra=d("100.00"),
                    cant_stock=d("14"),
                )
            )
            latex.cargar_lotes(
                [(d("4"), date(2026, 10, 27)), (d("10"), date(2026, 12, 6))],
                fecha=date(2026, 10, 27),
            )
            orden = OrdenPago.crear(cajero, [("LAT001", d("12"))], "")

            reloj.move_to(momento(28, 0, 0))
            ProductoEmpaquetado.objects.get(pk=latex.pk).quitar_lotes_vencidos(
                fecha=date(2026, 10, 28)
            )
            assert stock("LAT001") == 10

            reloj.move_to(momento(28, 0, 1))
            consulta(mercado_pago, ORD, pagada(leer(orden), ORD))
            revisar_en_mercadopago(leer(orden))
            revisar_en_mercadopago(leer(orden))

        assert not Venta.objects.exists()
        assert stock("LAT001") == 10
        assert (leer(orden).estado, leer(orden).venta) == ("Sin registrar", None)
        assert [(x["operacion"], x["usuario"], x["detalle"], x["exito"]) for x in anuncios] == [
            (
                "Pago sin registrar",
                cajero,
                f"Orden de Mercado Pago {ORD} por $ 2.688,00: "
                "No hay stock suficiente para registrar la venta. LAT001: hay 10.",
                True,
            )
        ]


@pytest.mark.django_db
class TestElPagoDespuesDeVencidaOCancelada:
    def test_queda_sin_registrar(self, cajero, productos, mercado_pago, reloj, anuncios):
        """[CP-2305]"""
        from apps.ventas.mercadopago import revisar_en_mercadopago

        crea(mercado_pago, ORD, ORD2)
        a = OrdenPago.crear(cajero, DOS_TORNILLOS, "")
        b = OrdenPago.crear(cajero, DOS_TORNILLOS, "")
        OrdenPago.objects.filter(pk=a.pk).update(estado="Vencida")
        OrdenPago.objects.filter(pk=b.pk).update(estado="Cancelada")
        reloj.move_to(momento(27, 10, 40))
        consulta(mercado_pago, ORD, pagada(a, ORD))
        consulta(mercado_pago, ORD2, pagada(b, ORD2))

        revisar_en_mercadopago(leer(a))
        revisar_en_mercadopago(leer(b))

        assert not Venta.objects.exists()
        assert stock("TOR001") == 40
        assert leer(a).estado == leer(b).estado == "Sin registrar"
        assert [(x["operacion"], x["usuario"], x["detalle"]) for x in anuncios] == [
            (
                "Pago sin registrar",
                cajero,
                f"Orden de Mercado Pago {id_mp} por $ 358,40: La orden de pago ya no está pendiente.",
            )
            for id_mp in (ORD, ORD2)
        ]


@pytest.mark.django_db
class TestElEstadoSinRegistrar:
    @pytest.fixture
    def orden(self, cajero, productos, reloj):
        return OrdenPago.crear(cajero, DOS_TORNILLOS, "")

    def test_se_acepta_sin_venta(self, orden):
        """[CP-2306] paso 1"""
        orden.estado = "Sin registrar"
        orden.full_clean()
        orden.save()
        assert leer(orden).estado == "Sin registrar"

    def test_la_base_rechaza_una_venta_o_un_estado_desconocido(self, orden, venta):
        """[CP-2306] pasos 2 y 3"""
        with pytest.raises(IntegrityError), transaction.atomic():
            OrdenPago.objects.filter(pk=orden.pk).update(estado="Sin registrar", venta=venta)
        with pytest.raises(IntegrityError), transaction.atomic():
            OrdenPago.objects.filter(pk=orden.pk).update(estado="Pagada")


@pytest.mark.django_db
class TestElComandoConfigurarMercadoPago:
    def correr(self):
        salida = io.StringIO()
        call_command("configurar_mercadopago", stdout=salida, stderr=salida)
        return salida.getvalue()

    def test_sin_token(self, mercado_pago, settings):
        """[CP-2307] paso 1"""
        sin_token(settings)
        assert "MERCADOPAGO_ACCESS_TOKEN" in self.correr()
        assert mercado_pago.pedidos == []

    def test_crea_la_sucursal_y_la_caja(self, mercado_pago):
        """[CP-2307] paso 2"""
        mercado_pago.responder("GET", "/users/me", 200, {"id": 1403498245})
        mercado_pago.responder("GET", "/pos", 200, {"paging": {"total": 0}, "results": []})
        mercado_pago.responder(
            "POST",
            "/users/1403498245/stores",
            201,
            {"id": 1234567, "external_id": "GAMA001"},
        )
        mercado_pago.responder(
            "POST",
            "/v2/pos",
            201,
            {"id": 7654321, "external_id": CAJA, "store_id": "1234567"},
        )

        salida = self.correr()

        [sucursal] = mercado_pago.de("POST", "/users/1403498245/stores")
        assert sucursal.encabezados["Authorization"] == f"Bearer {TOKEN}"
        assert sucursal.cuerpo["name"] == "Gama ferretería"
        assert sucursal.cuerpo["external_id"] == "GAMA001"
        ubicacion = sucursal.cuerpo["location"]
        assert (ubicacion["street_name"], ubicacion["street_number"]) == (
            "Calle de Ejemplo",
            "1234",
        )
        assert (ubicacion["city_name"], ubicacion["state_name"]) == (
            "Posadas",
            "Misiones",
        )
        assert (ubicacion["latitude"], ubicacion["longitude"]) == (-27.3671, -55.8961)
        assert ubicacion["reference"] == "Datos de ejemplo"
        horario = [
            {"open": "08:00", "close": "12:00"},
            {"open": "16:00", "close": "20:00"},
        ]
        dias = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday")
        assert sucursal.cuerpo["business_hours"] == {dia: horario for dia in dias}

        [caja] = mercado_pago.de("POST", "/v2/pos")
        assert caja.cuerpo["name"] == "Caja 1"
        assert str(caja.cuerpo["store_id"]) == "1234567"
        assert caja.cuerpo["external_id"] == CAJA
        assert caja.cuerpo["config"]["qr"]["operating_mode"] == "pdv"
        assert (
            "Caja creada: GAMA001CAJA1. Cargue MERCADOPAGO_CAJA=GAMA001CAJA1 en el .env." in salida
        )

    def test_la_caja_ya_existe(self, mercado_pago):
        """[CP-2307] paso 3"""
        mercado_pago.responder("GET", "/users/me", 200, {"id": 1403498245})
        mercado_pago.responder(
            "GET",
            "/pos",
            200,
            {"paging": {"total": 1}, "results": [{"id": 7654321, "external_id": CAJA}]},
        )

        assert "ya existe" in self.correr()
        assert [p for p in mercado_pago.pedidos if p.metodo == "POST"] == []
