"""
Pruebas de Mercado Pago real en pantalla — Gestión Gama.

Pruebas de integración de la ventana del cobro con la orden creada en Mercado
Pago: el QR real, la falla al crear la orden, la consulta que le pregunta a
Mercado Pago, el webhook con el aviso de Mercado Pago, cancelar y simular, el
cobro de una reserva, el pago que no se pudo registrar y los recorridos
completos de la venta y de la reserva.

Fuentes: CU-76 y CU-80 (secuencia alternativa 6), RNF-17, el riesgo R-02 y las
decisiones del autor D-1316 a D-1329 (en los documentos de pruebas de ventas).

Ninguna prueba se conecta a Mercado Pago (D-1328): las respuestas las da
`MercadoPagoSimulado` (en test_mercadopago.py). El aviso de Mercado Pago es un
POST sin `X-Firma` a `/ventas/pasarela/aviso/?data.id=<orden>&type=order`, con
el cuerpo de ejemplo de la documentación de Mercado Pago.
"""

import json
import logging
import re
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Lote, Producto, ProductoEmpaquetado
from apps.ventas.models import OrdenPago, Reserva, Venta
from apps.ventas.servicios import unidades_en_cobro

from . import test_vistas_cobro as cobro
from . import test_vistas_cobro_reserva as cobro_reserva
from .conftest import en_noviembre, momento
from .test_mercadopago import (  # noqa: F401 (fixture)
    ORD,
    ORD2,
    ORD3,
    ORD4,
    QR,
    crea,
    consulta,
    error_mp,
    mercado_pago,
    orden_mp,
    pagada,
    sin_conexion,
)
from .test_vistas_cobro import productos  # noqa: F401 (fixture)

PAGANDO = "el cliente está pagando. espere el resultado."
SIN_COMUNICACION = "no se pudo comunicar con mercado pago. intente nuevamente."
NO_SE_GENERO = (
    "no se pudo generar el cobro con mercado pago. intente nuevamente o elija otro método de pago."
)
SIN_REGISTRAR = "el pago se aprobó en mercado pago, pero no se pudo registrar la venta:"
AVISE = "avise al gerente."


# ---------------------------------------------------------------------------- ayudas


def esperar_el_pago(navegador, *productos_cargados):
    """Carga los productos (por defecto, 2 de TOR001) y confirma con Mercado Pago."""
    cargada = cobro.cargar(navegador, *(productos_cargados or [("TOR001", "2")]))
    return cobro.confirmar_con_mercado_pago(navegador, cargada)


def la_orden(id_mp):
    return OrdenPago.objects.get(id_mercadopago=id_mp)


def clave(id_mp):
    return str(la_orden(id_mp).clave_cobro)


def el_qr(respuesta):
    """La imagen SVG del QR en la ventana, o None."""
    encontrado = re.search(r"<svg.*?</svg>", respuesta.content.decode(), re.S)
    return encontrado.group(0) if encontrado else None


def aviso_mp(id_mp, en_la_direccion=True, tipo=True, **opciones):
    """
    El aviso de Mercado Pago al webhook, sin sesión, con el control de CSRF
    activo y sin `X-Firma`, con el cuerpo de ejemplo de su documentación.
    """
    cuerpo = {
        "action": "order.processed",
        "api_version": "v1",
        "application_id": "7364289770550796",
        "data": {
            "external_reference": "ER_123456",
            "id": id_mp,
            "status": "processed",
            "status_detail": "accredited",
            "total_amount": "30.00",
            "type": "qr",
            "version": 2,
        },
        "date_created": "2025-05-12T22:46:59.635090485Z",
        "live_mode": False,
        "user_id": "1403498245",
    }
    if tipo:
        cuerpo["type"] = "order"
    direccion = reverse("ventas:aviso_pasarela")
    if en_la_direccion:
        direccion += f"?data.id={id_mp}" + ("&type=order" if tipo else "")
    return Client(enforce_csrf_checks=True, **opciones).post(
        direccion, json.dumps(cuerpo), content_type="application/json"
    )


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def en_cobro(codigo):
    return unidades_en_cobro(Producto.objects.get(cod_producto=codigo))


def operaciones(anuncios):
    return [(a["operacion"], a["exito"]) for a in anuncios]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def configuracion(settings):
    """La pasarela simulada, con la clave secreta del webhook y el plazo de 5 minutos."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = cobro.SECRETO
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


@pytest.fixture
def reloj():
    with freeze_time(cobro.AHORA) as congelado:
        yield congelado


@pytest.fixture
def en_noviembre_10(db):
    with freeze_time(en_noviembre(10, 10)) as congelado:
        yield congelado


def latex_con_lote_por_vencer(datos_paquete):
    """LAT001 de CP-2293: stock 20, "Liquidación látex" y los lotes C (27/10), A (30/10) y B (06/12)."""
    latex = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Látex interior 4 L",
            cod_producto="LAT001",
            es_expirable=True,
            precio_compra=Decimal("100.00"),
            cant_stock=Decimal("20"),
        )
    )
    DescPorExpiracion.crear("Liquidación látex", 30, 5, latex).producto.cargar_lotes(
        [
            (Decimal("4"), date(2026, 10, 27)),
            (Decimal("6"), date(2026, 10, 30)),
            (Decimal("10"), date(2026, 12, 6)),
        ],
        fecha=date(2026, 10, 27),
    )
    return latex


# ############################################################################
# 25. MERCADO PAGO REAL EN PANTALLA — D-1316 a D-1329
# ############################################################################


@pytest.mark.django_db
class TestLaVentanaConElQrDeMercadoPago:
    def test_el_qr_real_y_los_botones(self, navegador, productos, mercado_pago, reloj, settings):
        """[CP-2308]"""
        crea(mercado_pago, ORD, ORD2)

        # Paso 1.
        respuesta = esperar_el_pago(navegador)
        visible = cobro.texto(respuesta)
        assert la_orden(ORD).estado == "Pendiente"
        assert el_qr(respuesta) is not None
        assert "qr simulado" not in visible
        for dato in (
            "$ 358,40",
            "vence a las 10:35",
            "esperando el pago",
            "simular pago aprobado",
            "simular pago rechazado",
            "cancelar el cobro",
        ):
            assert dato in visible, dato
        assert 'hx-trigger="every 3s"' in respuesta.content.decode()

        # Paso 2: sin la pasarela simulada.
        settings.PASARELA_SIMULADA = False
        visible = cobro.texto(segunda := esperar_el_pago(navegador))
        assert el_qr(segunda) is not None
        assert "cancelar el cobro" in visible
        assert "simular pago" not in visible

        # Paso 3: sin token.
        settings.PASARELA_SIMULADA = True
        settings.MERCADOPAGO_ACCESS_TOKEN = ""
        pedidos = len(mercado_pago.pedidos)
        tercera = esperar_el_pago(navegador)
        assert len(mercado_pago.pedidos) == pedidos
        assert "qr simulado" in cobro.texto(tercera)
        assert el_qr(tercera) is None


@pytest.mark.django_db
class TestMercadoPagoFallaAlCrearLaOrdenEnPantalla:
    def test_la_venta_vuelve_a_la_carga(self, navegador, productos, mercado_pago, reloj, anuncios):
        """[CP-2309] paso 1"""
        mercado_pago.responder("POST", "/v1/orders", falla=sin_conexion())

        respuesta = esperar_el_pago(navegador)

        assert cobro.vuelve_a_la_carga(respuesta, NO_SE_GENERO)
        # Es el aviso de la ventana, no un error de lo cargado (que está bien).
        assert respuesta.context["aviso"].lower() == NO_SE_GENERO
        assert not respuesta.context["form_confirmar_venta"].errors.get("cargas")
        assert OrdenPago.objects.get().estado == "Cancelada"
        assert (stock("TOR001"), en_cobro("TOR001")) == (40, 0)
        assert not Venta.objects.exists()
        assert anuncios == []

    def test_la_reserva_vuelve_a_la_confirmacion(
        self, en_noviembre_10, navegador, reservas_de_promociones, mercado_pago, anuncios
    ):
        """[CP-2309] paso 2"""
        mercado_pago.responder("POST", "/v1/orders", falla=sin_conexion())
        primera = reservas_de_promociones.primera

        respuesta = cobro_reserva.aceptar_con_mercado_pago(navegador, primera)

        visible = cobro_reserva.texto(respuesta)
        assert "confirmar reserva" in visible and "rva-00000001" in visible
        assert NO_SE_GENERO in visible
        assert 'name="metodo_de_pago"' in respuesta.content.decode()
        assert cobro_reserva.la_orden(primera).estado == "Cancelada"
        assert Reserva.objects.get(pk=primera.pk).estado == "Pendiente"
        assert not Venta.objects.exists()
        assert anuncios == []


@pytest.mark.django_db
class TestLaConsultaLePreguntaAMercadoPago:
    def test_registra_la_venta_sin_esperar_el_aviso(
        self, navegador, ana, productos, mercado_pago, reloj, anuncios
    ):
        """[CP-2310]"""
        crea(mercado_pago, ORD)
        esperar_el_pago(navegador)
        orden = la_orden(ORD)

        # Paso 1: espera el pago.
        consulta(mercado_pago, ORD, orden_mp(ORD, referencia=str(orden.clave_cobro)))
        respuesta = cobro.pedir(navegador, "estado_cobro", orden=clave(ORD))
        assert respuesta.status_code == 204
        assert not Venta.objects.exists()

        # Paso 2: pagada.
        reloj.move_to(momento(27, 10, 32))
        mercado_pago.respuestas[("GET", f"/v1/orders/{ORD}")] = []
        consulta(mercado_pago, ORD, pagada(orden, ORD))
        respuesta = cobro.pedir(navegador, "estado_cobro", orden=clave(ORD))
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.metodo_de_pago, venta.usuario) == (
            "VTA-00000001",
            "Mercado Pago",
            ana,
        )
        assert stock("TOR001") == 38
        assert operaciones(anuncios) == [("Registro de venta", True)]
        assert anuncios[0]["usuario"] == ana

        # Paso 3.
        assert "venta vta-00000001 registrada con éxito." in cobro.texto(
            navegador.get(reverse("ventas:ventas"))
        )


@pytest.mark.django_db
class TestElWebhookConElAvisoDeMercadoPago:
    def test_toma_solo_el_identificador(
        self, navegador, productos, mercado_pago, reloj, anuncios, settings, caplog
    ):
        """[CP-2311]"""
        crea(mercado_pago, ORD, ORD2)
        esperar_el_pago(navegador)
        esperar_el_pago(navegador)
        consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))
        consulta(mercado_pago, ORD2, pagada(la_orden(ORD2), ORD2))

        # Paso 1: el identificador en la dirección.
        respuesta = aviso_mp(ORD)
        assert respuesta.status_code == 200
        assert mercado_pago.de("GET", f"/v1/orders/{ORD}")
        assert la_orden(ORD).estado == "Aprobada"
        assert la_orden(ORD).venta.cod_venta == "VTA-00000001"
        assert operaciones(anuncios) == [("Registro de venta", True)]

        # Paso 2: el identificador y el tipo solo en el cuerpo.
        assert aviso_mp(ORD2, en_la_direccion=False).status_code == 200
        assert la_orden(ORD2).estado == "Aprobada"
        assert la_orden(ORD2).venta.cod_venta == "VTA-00000002"

        # Paso 3: un identificador que no es de ninguna orden.
        desconocida = "ORD01JV3AW3NFSTSTB669F41NOEXI"
        with caplog.at_level(logging.WARNING):
            assert aviso_mp(desconocida).status_code == 200
        assert desconocida in caplog.text
        assert Venta.objects.count() == 2

        # Paso 4: sin token.
        settings.MERCADOPAGO_ACCESS_TOKEN = ""
        pedidos = len(mercado_pago.pedidos)
        caplog.clear()
        with caplog.at_level(logging.WARNING):
            assert aviso_mp(ORD).status_code == 200
        assert len(mercado_pago.pedidos) == pedidos
        assert caplog.text
        assert Venta.objects.count() == 2
        assert len(anuncios) == 2


@pytest.mark.django_db
class TestElWebhookNoLeCreeAlAviso:
    def test_mercado_pago_dice_que_espera_el_pago(
        self, navegador, productos, mercado_pago, reloj, anuncios
    ):
        """[CP-2312]"""
        crea(mercado_pago, ORD)
        esperar_el_pago(navegador)
        consulta(mercado_pago, ORD, orden_mp(ORD, referencia=clave(ORD)))

        respuesta = aviso_mp(ORD)

        assert respuesta.status_code == 200
        assert mercado_pago.de("GET", f"/v1/orders/{ORD}")
        assert la_orden(ORD).estado == "Pendiente"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert anuncios == []


@pytest.mark.django_db
class TestElWebhookSinFirmaNiDatosYLaFalla:
    def test_sin_firma_ni_datos_de_mercado_pago(
        self, navegador, productos, mercado_pago, reloj, anuncios, caplog
    ):
        """[CP-2313] pasos 1 y 2"""
        crea(mercado_pago, ORD)
        esperar_el_pago(navegador)
        consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))

        with caplog.at_level(logging.WARNING):
            assert cobro.avisar(clave(ORD), "aprobado", firma=False).status_code == 403
            assert aviso_mp(ORD, tipo=False).status_code == 403
        assert caplog.text
        assert not mercado_pago.de("GET", f"/v1/orders/{ORD}")
        assert la_orden(ORD).estado == "Pendiente"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert anuncios == []

    def test_la_falla_inesperada_responde_500(
        self, navegador, productos, mercado_pago, reloj, anuncios
    ):
        """[CP-2313] paso 3"""
        crea(mercado_pago, ORD)
        esperar_el_pago(navegador)
        consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))

        with patch.object(Venta, "guardar_venta", side_effect=RuntimeError("falla de prueba")):
            respuesta = aviso_mp(ORD, raise_request_exception=False)

        assert respuesta.status_code == 500
        assert operaciones(anuncios) == [("Registro de venta", False)]
        assert la_orden(ORD).estado == "Pendiente"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()


@pytest.mark.django_db
class TestCancelarElCobroConMercadoPago:
    def test_segun_lo_que_responde_mercado_pago(
        self, navegador, productos, mercado_pago, reloj, anuncios
    ):
        """[CP-2314]"""
        crea(mercado_pago, ORD, ORD2, ORD3, ORD4)
        for _ in range(4):
            esperar_el_pago(navegador)

        # Paso 1: Mercado Pago la cancela.
        mercado_pago.responder("POST", f"/v1/orders/{ORD}/cancel", 200, orden_mp(ORD, "canceled"))
        respuesta = cobro.pedir(navegador, "cancelar_cobro", orden=clave(ORD))
        assert len(mercado_pago.de("POST", f"/v1/orders/{ORD}/cancel")) == 1
        assert la_orden(ORD).estado == "Cancelada"
        assert cobro.vuelve_a_la_carga(respuesta)
        assert cobro.RECHAZO not in cobro.texto(respuesta)

        # Paso 2: el cliente está pagando.
        mercado_pago.responder(
            "POST", f"/v1/orders/{ORD2}/cancel", 409, error_mp("instore_order_locked_error")
        )
        respuesta = cobro.pedir(navegador, "cancelar_cobro", orden=clave(ORD2))
        assert la_orden(ORD2).estado == "Pendiente"
        assert PAGANDO in cobro.texto(respuesta)
        assert respuesta.headers.get("HX-Refresh") is None

        # Paso 3: ya estaba pagada.
        mercado_pago.responder(
            "POST", f"/v1/orders/{ORD3}/cancel", 409, error_mp("order_already_processed")
        )
        consulta(mercado_pago, ORD3, pagada(la_orden(ORD3), ORD3))
        respuesta = cobro.pedir(navegador, "cancelar_cobro", orden=clave(ORD3))
        assert la_orden(ORD3).estado == "Aprobada"
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert operaciones(anuncios) == [("Registro de venta", True)]

        # Paso 4: Mercado Pago no responde (ni a la cancelación ni a la consulta).
        mercado_pago.responder("POST", f"/v1/orders/{ORD4}/cancel", falla=sin_conexion())
        consulta(mercado_pago, ORD4, falla=sin_conexion())
        respuesta = cobro.pedir(navegador, "cancelar_cobro", orden=clave(ORD4))
        assert la_orden(ORD4).estado == "Pendiente"
        assert SIN_COMUNICACION in cobro.texto(respuesta)
        assert Venta.objects.count() == 1


@pytest.mark.django_db
class TestLosBotonesDeLaSimulacionConMercadoPago:
    def simular(self, navegador, id_mp, resultado):
        return cobro.pedir(navegador, "simular_pago", orden=clave(id_mp), resultado=resultado)

    def test_primero_cancelan_en_mercado_pago(
        self, navegador, productos, mercado_pago, reloj, anuncios
    ):
        """[CP-2315]"""
        crea(mercado_pago, ORD, ORD2, ORD3, ORD4)
        for _ in range(4):
            esperar_el_pago(navegador)

        # Paso 1: aprobado.
        mercado_pago.responder("POST", f"/v1/orders/{ORD}/cancel", 200, orden_mp(ORD, "canceled"))
        respuesta = self.simular(navegador, ORD, "aprobado")
        assert len(mercado_pago.de("POST", f"/v1/orders/{ORD}/cancel")) == 1
        assert la_orden(ORD).estado == "Aprobada"
        assert la_orden(ORD).venta.cod_venta == "VTA-00000001"
        assert stock("TOR001") == 38
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert operaciones(anuncios) == [("Registro de venta", True)]

        # Paso 2: rechazado.
        mercado_pago.responder("POST", f"/v1/orders/{ORD2}/cancel", 200, orden_mp(ORD2, "canceled"))
        respuesta = self.simular(navegador, ORD2, "rechazado")
        assert len(mercado_pago.de("POST", f"/v1/orders/{ORD2}/cancel")) == 1
        assert la_orden(ORD2).estado == "Rechazada"
        assert cobro.vuelve_a_la_carga(respuesta, cobro.RECHAZO)

        # Paso 3: el cliente está pagando.
        mercado_pago.responder(
            "POST", f"/v1/orders/{ORD3}/cancel", 409, error_mp("instore_order_locked_error")
        )
        respuesta = self.simular(navegador, ORD3, "aprobado")
        assert la_orden(ORD3).estado == "Pendiente"
        assert PAGANDO in cobro.texto(respuesta)

        # Paso 4: Mercado Pago no responde (ni a la cancelación ni a la consulta).
        mercado_pago.responder("POST", f"/v1/orders/{ORD4}/cancel", falla=sin_conexion())
        consulta(mercado_pago, ORD4, falla=sin_conexion())
        respuesta = self.simular(navegador, ORD4, "rechazado")
        assert la_orden(ORD4).estado == "Pendiente"
        assert SIN_COMUNICACION in cobro.texto(respuesta)

        assert Venta.objects.count() == 1
        assert len(anuncios) == 1


@pytest.mark.django_db
class TestElCobroDeUnaReservaConMercadoPago:
    def test_consultar_cancelar_y_simular(
        self, en_noviembre_10, navegador, reservas_de_promociones, mercado_pago, anuncios
    ):
        """[CP-2316]"""
        primera, tercera = reservas_de_promociones.primera, reservas_de_promociones.tercera
        crea(mercado_pago, ORD, ORD2)

        # Paso 1: la ventana del cobro.
        respuesta = cobro_reserva.aceptar_con_mercado_pago(navegador, primera)
        visible = cobro_reserva.texto(respuesta)
        assert el_qr(respuesta) is not None
        assert "qr simulado" not in visible
        assert "$ 3.584,00" in visible and "vence a las 10:05" in visible
        assert "simular pago aprobado" in visible and "cancelar el cobro" in visible
        cobro_reserva.aceptar_con_mercado_pago(navegador, tercera)

        # Paso 2: la consulta encuentra el pago.
        consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))
        respuesta = cobro_reserva.enviar(
            navegador, "estado_cobro_reserva", primera.pk, orden=clave(ORD)
        )
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert Venta.objects.get().cod_venta == "VTA-00000001"
        assert cobro_reserva.estados()["RVA-00000001"] == "Confirmada"
        assert operaciones(anuncios) == [("Confirmación de reserva", True)]

        # Paso 3: cancelar con el cliente pagando.
        mercado_pago.responder(
            "POST", f"/v1/orders/{ORD2}/cancel", 409, error_mp("instore_order_locked_error")
        )
        respuesta = cobro_reserva.enviar(
            navegador, "cancelar_cobro_reserva", tercera.pk, orden=clave(ORD2)
        )
        assert la_orden(ORD2).estado == "Pendiente"
        assert PAGANDO in cobro_reserva.texto(respuesta)

        # Paso 4: simular el rechazo.
        mercado_pago.respuestas[("POST", f"/v1/orders/{ORD2}/cancel")] = []
        mercado_pago.responder("POST", f"/v1/orders/{ORD2}/cancel", 200, orden_mp(ORD2, "canceled"))
        respuesta = cobro_reserva.enviar(
            navegador,
            "simular_pago_reserva",
            tercera.pk,
            orden=clave(ORD2),
            resultado="rechazado",
        )
        assert la_orden(ORD2).estado == "Rechazada"
        visible = cobro_reserva.texto(respuesta)
        assert "confirmar reserva" in visible and cobro_reserva.RECHAZO in visible
        assert cobro_reserva.estados()["RVA-00000003"] == "Pendiente"


@pytest.mark.django_db
class TestVolverAAbrirElCobroDeUnaReserva:
    def test_muestra_el_mismo_qr(
        self, en_noviembre_10, navegador, reservas_de_promociones, mercado_pago
    ):
        """[CP-2317]"""
        primera = reservas_de_promociones.primera
        crea(mercado_pago, ORD)

        primera_vez = cobro_reserva.aceptar_con_mercado_pago(navegador, primera)
        en_noviembre_10.move_to(en_noviembre(10, 10, 2))
        otra_vez = cobro_reserva.abrir(navegador, primera.pk)

        assert el_qr(primera_vez) is not None
        assert el_qr(otra_vez) == el_qr(primera_vez)
        assert "vence a las 10:05" in cobro_reserva.texto(otra_vez)
        assert len(mercado_pago.de("POST", "/v1/orders")) == 1
        assert OrdenPago.objects.count() == 1


@pytest.mark.django_db
class TestElPagoSinRegistrarConLaVentanaAbierta:
    def test_en_la_venta(self, navegador, ana, datos_paquete, mercado_pago, anuncios):
        """[CP-2318] pasos 1 y 2"""
        crea(mercado_pago, ORD, monto="627.20")
        with freeze_time(momento(27, 23, 58)) as reloj:
            latex = latex_con_lote_por_vencer(datos_paquete)
            esperar_el_pago(navegador, ("LAT001", "4"))

            reloj.move_to(momento(28, 0, 0))
            ProductoEmpaquetado.objects.get(pk=latex.pk).quitar_lotes_vencidos(
                fecha=date(2026, 10, 28)
            )
            reloj.move_to(momento(28, 0, 1))
            consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))
            respuesta = cobro.pedir(navegador, "estado_cobro", orden=clave(ORD))

        assert la_orden(ORD).estado == "Sin registrar"
        assert not Venta.objects.exists()
        assert stock("LAT001") == 16
        assert operaciones(anuncios) == [("Pago sin registrar", True)]
        visible = cobro.texto(respuesta)
        assert cobro.cargadas(respuesta) == [("LAT001", Decimal("4"))]
        assert cobro.mercado_pago_elegido(respuesta) is not None
        assert (
            "el pago se aprobó en mercado pago, pero no se pudo registrar la venta: "
            "no hay stock suficiente para registrar la venta. "
            "lat001: el lote del 27/10/2026 tiene 0. avise al gerente."
        ) in visible

    def test_en_la_reserva(
        self, en_noviembre_10, navegador, reservas_de_promociones, mercado_pago, anuncios
    ):
        """[CP-2318] paso 3"""
        segunda = reservas_de_promociones.segunda
        crea(mercado_pago, ORD2)
        cobro_reserva.aceptar_con_mercado_pago(navegador, segunda)
        latex = reservas_de_promociones.latex
        Lote.objects.filter(producto_id=latex.pk, fecha_expiracion=date(2026, 11, 12)).delete()
        Producto.objects.filter(pk=latex.pk).update(cant_stock=Decimal("50"))
        consulta(mercado_pago, ORD2, pagada(la_orden(ORD2), ORD2))

        respuesta = cobro_reserva.enviar(
            navegador, "estado_cobro_reserva", segunda.pk, orden=clave(ORD2)
        )

        assert la_orden(ORD2).estado == "Sin registrar"
        assert cobro_reserva.estados()["RVA-00000002"] == "Pendiente"
        assert not Venta.objects.exists()
        visible = cobro_reserva.texto(respuesta)
        assert "confirmar reserva" in visible and "rva-00000002" in visible
        assert SIN_REGISTRAR in visible and AVISE in visible
        assert operaciones(anuncios) == [("Pago sin registrar", True)]


@pytest.mark.django_db
class TestRecorridoDeUnaVentaConMercadoPago:
    def test_de_principio_a_fin(self, navegador, ana, productos, mercado_pago, reloj, anuncios):
        """[CP-2321]"""
        crea(mercado_pago, ORD, monto="1747.20")

        # Paso 1.
        respuesta = cobro.pedir(navegador, "registrar_venta")
        assert cobro.cargadas(respuesta) == []
        # Paso 2.
        cargada = cobro.cargar(navegador, ("TOR001", "2"), ("LAT001", "8"))
        assert "total $ 1.747,20" in cobro.texto(cargada)
        # Paso 3.
        respuesta = cobro.confirmar_con_mercado_pago(navegador, cargada)
        [pedido] = mercado_pago.de("POST", "/v1/orders")
        assert pedido.cuerpo["total_amount"] == "1747.20"
        visible = cobro.texto(respuesta)
        assert el_qr(respuesta) is not None
        assert "$ 1.747,20" in visible and "vence a las 10:35" in visible
        assert (stock("TOR001"), stock("LAT001")) == (40, 16)

        # Paso 4: el aviso de Mercado Pago.
        consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))
        assert aviso_mp(ORD).status_code == 200
        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.estado, venta.metodo_de_pago, venta.usuario) == (
            "VTA-00000001",
            "Exitosa",
            "Mercado Pago",
            ana,
        )
        assert (venta.precio_total, venta.ganancia) == (Decimal("1747.20"), Decimal("747.20"))
        assert (stock("TOR001"), stock("LAT001")) == (38, 8)
        assert list(
            Lote.objects.filter(producto__cod_producto="LAT001").values_list(
                "fecha_expiracion", "cant_unidades"
            )
        ) == [(date(2026, 12, 6), Decimal("8"))]
        [registro] = anuncios
        assert (registro["operacion"], registro["detalle"], registro["exito"]) == (
            "Registro de venta",
            "Total $ 1.747,20 con Mercado Pago",
            True,
        )
        assert LogAuditoria.objects.filter(operacion="Registro de venta").count() == 1

        # Paso 5.
        respuesta = cobro.pedir(navegador, "estado_cobro", orden=clave(ORD))
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert "venta vta-00000001 registrada con éxito." in cobro.texto(
            navegador.get(reverse("ventas:ventas"))
        )


@pytest.mark.django_db
class TestRecorridoDeUnaReservaConMercadoPago:
    def test_de_principio_a_fin(
        self, en_noviembre_10, navegador, ana, reservas_de_promociones, mercado_pago, anuncios
    ):
        """[CP-2322]"""
        primera = reservas_de_promociones.primera
        crea(mercado_pago, ORD, monto="3584.00")

        # Paso 1.
        respuesta = cobro_reserva.abrir(navegador, primera.pk)
        assert "rva-00000001" in cobro_reserva.texto(respuesta)
        # Paso 2.
        respuesta = cobro_reserva.aceptar_con_mercado_pago(navegador, primera)
        [pedido] = mercado_pago.de("POST", "/v1/orders")
        assert pedido.cuerpo["total_amount"] == "3584.00"
        visible = cobro_reserva.texto(respuesta)
        assert el_qr(respuesta) is not None
        assert "$ 3.584,00" in visible and "vence a las 10:05" in visible
        assert stock("TOR001") == 30

        # Paso 3.
        en_noviembre_10.move_to(en_noviembre(10, 10, 2))
        consulta(mercado_pago, ORD, pagada(la_orden(ORD), ORD))
        respuesta = cobro_reserva.enviar(
            navegador, "estado_cobro_reserva", primera.pk, orden=clave(ORD)
        )
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.metodo_de_pago) == ("VTA-00000001", "Mercado Pago")
        assert cobro_reserva.estados()["RVA-00000001"] == "Confirmada"
        assert stock("TOR001") == 28
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Confirmación de reserva", "RVA-00000001 (venta VTA-00000001)", True)
        ]

        # Paso 4.
        assert cobro_reserva.EXITO in cobro_reserva.texto(navegador.get(reverse("ventas:ventas")))
