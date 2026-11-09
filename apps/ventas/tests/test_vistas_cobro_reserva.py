"""
Pruebas de la confirmación de una reserva con Mercado Pago desde la pestaña de
reservas (paso 10d de ventas) — Gestión Gama.

Pruebas de integración: cada una usa la ventana de la confirmación y el webhook
con el cliente de pruebas de Django, como lo harían el navegador (pedidos de
HTMX) y la pasarela, y verifica lo que se muestra, lo que queda registrado y lo
que se anuncia.

Fuentes: CU-80 (secuencia alternativa 6 y excepción 6) y las decisiones del autor
D-522 a D-525 (con D-376 a D-382, D-509, D-510 y D-516 a D-520).

El cobro de la reserva tiene una dirección por paso, con el id de la reserva
(D-524):
  estado_cobro_reserva      POST  la consulta del estado, cada 3 segundos
  cancelar_cobro_reserva    POST  "Cancelar el cobro"
  simular_pago_reserva      POST  "Simular pago aprobado" y "Simular pago rechazado"
Los campos (orden, resultado) y el webhook (aviso_pasarela, con la firma en
X-Firma) son los del cobro de la venta común (D-378, D-379).

Fronteras simuladas (D-521): la reposición automática; la fecha y la hora se
fijan (martes 10/11/2026, 10:00); la pasarela es la simulada y el plazo del cobro
es de 5 minutos; el guardado de la orden y de la venta, para las fallas
inesperadas; los permisos se quitan con la respuesta provisoria.
"""

import hmac
import html
import json
import logging
import re
import uuid
from hashlib import sha256
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.inventario.models import Producto
from apps.usuarios.servicios import PERMISOS_PROVISORIOS
from apps.ventas.models import OrdenPago, Reserva, Venta

from .conftest import en_noviembre, nuevo_usuario

SECRETO = "secreto-de-prueba"
SIN_PERMISO = {"ventas.gestionar_reservas": {"gerente"}}
EN_CURSO = "la reserva tiene un cobro con mercado pago en curso."
EXITO = "reserva rva-00000001 confirmada: venta vta-00000001 registrada con éxito."
RECHAZO = "el pago fue rechazado. reintente o elija otro método de pago."
VENCIDO = "el pago no se confirmó dentro del plazo. reintente o elija otro método de pago."
FALLA = "no se pudo confirmar la reserva. intente nuevamente."
ROTO = "no se pudo leer el cobro de la reserva."
ROTO_VENTA = "no se pudo leer la venta en curso. cárguela de nuevo."
OBSOLETA = 'la reserva rva-00000001 se canceló: el descuento "verano" dejó de estar vigente.'
OPERACION = "Confirmación de reserva"


# ---------------------------------------------------------------------------- ayudas


def direccion(nombre, pk):
    return reverse(f"ventas:{nombre}", args=[pk])


def abrir(navegador, pk):
    return navegador.get(direccion("confirmar_reserva", pk), HTTP_HX_REQUEST="true")


def enviar(navegador, nombre, pk, **datos):
    return navegador.post(direccion(nombre, pk), datos, HTTP_HX_REQUEST="true")


def aceptar_con_mercado_pago(navegador, reserva):
    return enviar(
        navegador, "cobro_confirmacion_reserva", reserva.pk, metodo_de_pago="Mercado Pago"
    )


def la_orden(reserva):
    return OrdenPago.objects.filter(reserva_id=reserva.pk).order_by("-pk").first()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def boton(respuesta, nombre):
    """La etiqueta del botón con ese texto (con sus atributos)."""
    encontrado = re.search(
        rf"<button[^>]*>\s*{re.escape(nombre)}\s*</button>", respuesta.content.decode()
    )
    assert encontrado, nombre
    return html.unescape(encontrado.group(0))


def lista_de_reservas(navegador):
    return navegador.get(reverse("ventas:ventas"), {"pestana": "reservas"})


def estados():
    return dict(Reserva.objects.values_list("cod_reserva", "estado"))


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def metodo_elegido(respuesta):
    """El método de pago elegido en el selector y si Mercado Pago está deshabilitado."""
    contenido = respuesta.content.decode()
    efectivo = re.search(r'<option[^>]*value="Efectivo"[^>]*>', contenido)
    mercado_pago = re.search(r'<option[^>]*value="Mercado Pago"[^>]*>', contenido)
    return (
        efectivo is not None and "selected" in efectivo.group(0),
        mercado_pago is not None
        and re.search(r"\sdisabled[\s>]", mercado_pago.group(0)) is not None,
    )


def avisar(clave, estado):
    """El aviso firmado de la pasarela, como lo enviaría Mercado Pago (D-378)."""
    cuerpo = json.dumps({"orden": str(clave), "estado": estado}).encode()
    firma = hmac.new(SECRETO.encode(), cuerpo, sha256).hexdigest()
    return Client().post(
        reverse("ventas:aviso_pasarela"),
        cuerpo,
        content_type="application/json",
        HTTP_X_FIRMA=firma,
    )


def anunciados(anuncios):
    return [
        (a["usuario"], a["detalle"], a["exito"]) for a in anuncios if a["operacion"] == OPERACION
    ]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


@pytest.fixture(autouse=True)
def reloj():
    """
    La fecha y la hora, fijas antes de iniciar la sesión: la sesión dura 2
    horas, así que se inicia con la fecha ya fijada.
    """
    with freeze_time(en_noviembre(10, 10)) as congelado:
        yield congelado


@pytest.fixture(autouse=True)
def pasarela(settings):
    """La pasarela simulada, con la clave secreta y el plazo del cobro de 5 minutos."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = SECRETO
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


@pytest.fixture
def gerente(reloj):
    """El gerente (gerente@gama.com), con su sesión."""
    navegador = Client()
    navegador.force_login(nuevo_usuario("Gerente", "Gama", "gerente"))
    return navegador


# ############################################################################
# 16. CONFIRMAR UNA RESERVA CON MERCADO PAGO — CU-80, D-522 a D-525
# ############################################################################


@pytest.mark.django_db
class TestConfirmarUnaReservaConMercadoPago:
    def test_mercado_pago_se_puede_elegir(self, navegador, reloj, reservas_de_promociones):
        """[CP-999]"""
        respuesta = abrir(navegador, reservas_de_promociones.primera.pk)
        assert metodo_elegido(respuesta) == (True, False)

    def test_aceptar_con_mercado_pago_crea_la_orden_y_muestra_el_cobro(
        self, navegador, reloj, ana, reservas_de_promociones, anuncios
    ):
        """[CP-1000]"""
        primera = reservas_de_promociones.primera
        respuesta = aceptar_con_mercado_pago(navegador, primera)

        orden = la_orden(primera)
        assert (orden.estado, orden.usuario, orden.fecha_hora_vencimiento) == (
            "Pendiente",
            ana,
            en_noviembre(10, 10, 5),
        )
        assert stock("TOR001") == 28
        visible = texto(respuesta)
        assert "rva-00000001" in visible and "caja de tornillos 6x40" in visible
        assert "mercado pago" in visible
        assert "qr simulado $ 3.584,00" in visible
        assert "vence a las 10:05" in visible
        assert "esperando el pago…" in visible

        clave = str(orden.clave_cobro)
        aprobado = boton(respuesta, "Simular pago aprobado")
        assert direccion("simular_pago_reserva", primera.pk) in aprobado
        assert clave in aprobado and '"aprobado"' in aprobado
        rechazado = boton(respuesta, "Simular pago rechazado")
        assert direccion("simular_pago_reserva", primera.pk) in rechazado
        assert clave in rechazado and '"rechazado"' in rechazado
        cancelar = boton(respuesta, "Cancelar el cobro")
        assert direccion("cancelar_cobro_reserva", primera.pk) in cancelar and clave in cancelar

        consulta = re.search(
            r'<[^>]*hx-trigger="every 3s"[^>]*>', html.unescape(respuesta.content.decode())
        )
        assert consulta, "la consulta del estado"
        assert direccion("estado_cobro_reserva", primera.pk) in consulta.group(0)
        assert clave in consulta.group(0)
        assert "data-sin-carga" in consulta.group(0)

        assert 'name="cobro_efectuado"' not in respuesta.content.decode()
        assert not Venta.objects.exists()
        assert anuncios == []

    def test_el_pago_aprobado_confirma_la_reserva(
        self, navegador, reloj, ana, reservas_de_promociones, anuncios
    ):
        """[CP-1001]"""
        datos = reservas_de_promociones
        aceptar_con_mercado_pago(navegador, datos.primera)
        aceptar_con_mercado_pago(navegador, datos.tercera)
        clave = str(la_orden(datos.primera).clave_cobro)

        respuesta = enviar(navegador, "estado_cobro_reserva", datos.primera.pk, orden=clave)
        assert respuesta.status_code == 204

        reloj.move_to(en_noviembre(10, 10, 2))
        respuesta = enviar(
            navegador, "simular_pago_reserva", datos.primera.pk, orden=clave, resultado="aprobado"
        )
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.metodo_de_pago) == ("VTA-00000001", "Mercado Pago")
        assert estados()["RVA-00000001"] == "Confirmada"
        assert anunciados(anuncios) == [(ana, "RVA-00000001 (venta VTA-00000001)", True)]
        assert EXITO in texto(lista_de_reservas(navegador))

        assert avisar(la_orden(datos.tercera).clave_cobro, "aprobado").status_code == 200
        assert estados()["RVA-00000003"] == "Confirmada"
        assert Venta.objects.get(reserva_id=datos.tercera.pk).cod_venta == "VTA-00000002"
        assert anunciados(anuncios)[1:] == [(ana, "RVA-00000003 (venta VTA-00000002)", True)]
        respuesta = enviar(
            navegador,
            "estado_cobro_reserva",
            datos.tercera.pk,
            orden=str(la_orden(datos.tercera).clave_cobro),
        )
        assert respuesta.headers.get("HX-Refresh") == "true"

        # El mismo aviso otra vez: no registra nada ni se anuncia como falla.
        assert avisar(la_orden(datos.tercera).clave_cobro, "aprobado").status_code == 200
        assert Venta.objects.count() == 2
        assert anunciados(anuncios)[1:] == [(ana, "RVA-00000003 (venta VTA-00000002)", True)]

    def test_el_pago_rechazado_o_vencido_vuelve_al_metodo_de_pago(
        self, navegador, reloj, ana, reservas_de_promociones, anuncios
    ):
        """[CP-1002]"""
        primera = reservas_de_promociones.primera
        aceptar_con_mercado_pago(navegador, primera)
        respuesta = enviar(
            navegador,
            "simular_pago_reserva",
            primera.pk,
            orden=str(la_orden(primera).clave_cobro),
            resultado="rechazado",
        )
        visible = texto(respuesta)
        assert "confirmar reserva" in visible and "rva-00000001" in visible
        assert RECHAZO in visible
        assert 'name="metodo_de_pago"' in respuesta.content.decode()
        assert la_orden(primera).estado == "Rechazada"
        assert stock("TOR001") == 30

        reloj.move_to(en_noviembre(10, 10, 1))
        aceptar_con_mercado_pago(navegador, primera)
        reloj.move_to(en_noviembre(10, 10, 7))
        respuesta = enviar(
            navegador, "estado_cobro_reserva", primera.pk, orden=str(la_orden(primera).clave_cobro)
        )
        visible = texto(respuesta)
        assert "confirmar reserva" in visible and VENCIDO in visible
        assert la_orden(primera).estado == "Vencida"
        assert stock("TOR001") == 30

        assert not Venta.objects.exists()
        assert estados()["RVA-00000001"] == "Pendiente"
        assert anuncios == []

        # El pago se rechaza cuando la reserva ya quedó obsoleta: al volver se cancela.
        # La sesión dura 2 horas: se vuelve a iniciar después de cada salto.
        reloj.move_to(en_noviembre(11, 23, 58))
        navegador.force_login(ana)
        aceptar_con_mercado_pago(navegador, primera)
        reloj.move_to(en_noviembre(12, 0, 1))
        navegador.force_login(ana)
        respuesta = enviar(
            navegador,
            "simular_pago_reserva",
            primera.pk,
            orden=str(la_orden(primera).clave_cobro),
            resultado="rechazado",
        )
        assert OBSOLETA in texto(respuesta)
        assert 'name="metodo_de_pago"' not in respuesta.content.decode()
        assert estados()["RVA-00000001"] == "Anulada"

    def test_cancelar_el_cobro(self, navegador, reloj, reservas_de_promociones):
        """[CP-1003]"""
        primera = reservas_de_promociones.primera
        aceptar_con_mercado_pago(navegador, primera)
        respuesta = enviar(
            navegador,
            "cancelar_cobro_reserva",
            primera.pk,
            orden=str(la_orden(primera).clave_cobro),
        )
        visible = texto(respuesta)
        assert la_orden(primera).estado == "Cancelada"
        assert stock("TOR001") == 30
        assert "confirmar reserva" in visible
        assert 'name="metodo_de_pago"' in respuesta.content.decode()
        assert RECHAZO not in visible and VENCIDO not in visible

        aceptar_con_mercado_pago(navegador, primera)
        clave = la_orden(primera).clave_cobro
        assert avisar(clave, "aprobado").status_code == 200
        respuesta = enviar(navegador, "cancelar_cobro_reserva", primera.pk, orden=str(clave))
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert la_orden(primera).estado == "Aprobada"
        assert EXITO in texto(lista_de_reservas(navegador))

    def test_volver_al_cobro_en_curso(self, navegador, gerente, reloj, reservas_de_promociones):
        """[CP-1004]"""
        primera = reservas_de_promociones.primera
        aceptar_con_mercado_pago(navegador, primera)
        clave = str(la_orden(primera).clave_cobro)

        respuesta = abrir(navegador, primera.pk)
        visible = texto(respuesta)
        assert "qr simulado $ 3.584,00" in visible and "vence a las 10:05" in visible
        assert clave in boton(respuesta, "Cancelar el cobro")
        assert OrdenPago.objects.count() == 1

        respuestas = [
            abrir(gerente, primera.pk),
            gerente.get(direccion("cancelar_reserva", primera.pk), HTTP_HX_REQUEST="true"),
            enviar(gerente, "cobro_confirmacion_reserva", primera.pk, metodo_de_pago="Efectivo"),
            enviar(gerente, "aplicar_cancelacion_reserva", primera.pk),
        ]
        for respuesta in respuestas:
            assert EN_CURSO in texto(respuesta)

        assert OrdenPago.objects.get().estado == "Pendiente"
        assert estados()["RVA-00000001"] == "Pendiente"
        assert stock("TOR001") == 28

        # La orden pasó su plazo sin vencerse todavía: Confirmar la vence y abre el método.
        reloj.move_to(en_noviembre(10, 10, 6))
        respuesta = abrir(navegador, primera.pk)
        assert "qr simulado" not in texto(respuesta)
        assert 'name="metodo_de_pago"' in respuesta.content.decode()
        assert OrdenPago.objects.get().estado == "Vencida"
        assert stock("TOR001") == 30

    def test_acceso_al_cobro_de_la_reserva(
        self, navegador, gerente, reloj, settings, reservas_de_promociones
    ):
        """[CP-1005]"""
        datos = reservas_de_promociones
        aceptar_con_mercado_pago(navegador, datos.primera)
        aceptar_con_mercado_pago(gerente, datos.tercera)
        propia = str(la_orden(datos.primera).clave_cobro)
        ajena = str(la_orden(datos.tercera).clave_cobro)
        pasos = ("estado_cobro_reserva", "cancelar_cobro_reserva", "simular_pago_reserva")

        sin_sesion = Client()
        for nombre in pasos:
            respuesta = sin_sesion.post(
                direccion(nombre, datos.primera.pk), {"orden": propia, "resultado": "aprobado"}
            )
            assert respuesta.status_code == 302, nombre
            assert respuesta.url.startswith(reverse("usuarios:login")), nombre

        with patch.dict(PERMISOS_PROVISORIOS, SIN_PERMISO):
            for nombre in pasos:
                respuesta = enviar(
                    navegador, nombre, datos.primera.pk, orden=propia, resultado="aprobado"
                )
                assert "no tiene acceso para gestionar reservas." in texto(respuesta), nombre

        for nombre in pasos:
            for clave in (ajena, str(uuid.uuid4()), "abc"):
                respuesta = enviar(
                    navegador, nombre, datos.primera.pk, orden=clave, resultado="aprobado"
                )
                assert ROTO in texto(respuesta), (nombre, clave)
            respuesta = enviar(
                navegador, nombre, datos.tercera.pk, orden=propia, resultado="aprobado"
            )
            assert ROTO in texto(respuesta), nombre

        settings.PASARELA_SIMULADA = False
        respuesta = enviar(
            navegador, "simular_pago_reserva", datos.primera.pk, orden=propia, resultado="aprobado"
        )
        assert respuesta.status_code == 404

        # Sin el permiso, Confirmar no abre el cobro propio.
        with patch.dict(PERMISOS_PROVISORIOS, SIN_PERMISO):
            respuesta = abrir(navegador, datos.primera.pk)
        assert "no tiene acceso para gestionar reservas." in texto(respuesta)
        assert "qr simulado" not in texto(respuesta)

        # Con la pasarela no simulada, el cobro no muestra los botones de la simulación.
        visible = texto(abrir(navegador, datos.primera.pk))
        assert "qr simulado" in visible
        assert "simular pago" not in visible

        assert set(OrdenPago.objects.values_list("estado", flat=True)) == {"Pendiente"}
        assert not Venta.objects.exists()

    def test_falla_inesperada_en_el_cobro_de_la_reserva(
        self, navegador, reloj, ana, reservas_de_promociones, anuncios, caplog
    ):
        """[CP-1006]"""
        primera = reservas_de_promociones.primera
        with patch.object(OrdenPago, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = aceptar_con_mercado_pago(navegador, primera)
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert FALLA in texto(lista_de_reservas(navegador))
        assert anunciados(anuncios) == [(ana, "RVA-00000001", False)]
        assert not OrdenPago.objects.exists()
        assert stock("TOR001") == 30

        aceptar_con_mercado_pago(navegador, primera)
        clave = la_orden(primera).clave_cobro
        with patch.object(Venta, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(
                navegador,
                "simular_pago_reserva",
                primera.pk,
                orden=str(clave),
                resultado="aprobado",
            )
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert FALLA in texto(lista_de_reservas(navegador))
        assert [exito for _, _, exito in anunciados(anuncios)] == [False, False]
        assert la_orden(primera).estado == "Pendiente"

        caplog.clear()
        with (
            patch.object(Venta, "save", side_effect=DatabaseError("conexión perdida")),
            caplog.at_level(logging.ERROR),
        ):
            assert avisar(clave, "aprobado").status_code == 500
        assert la_orden(primera).estado == "Pendiente"
        # La falla queda en el registro del sistema.
        assert [
            registro.getMessage()
            for registro in caplog.records
            if registro.name == "apps.ventas.views.cobro"
        ] == ["No se pudo confirmar la reserva RVA-00000001."]

        assert not Venta.objects.exists()
        assert estados()["RVA-00000001"] == "Pendiente"

    def test_el_cobro_de_la_venta_comun_no_acepta_la_orden_de_una_reserva(
        self, navegador, reloj, reservas_de_promociones
    ):
        """[CP-1007]"""
        primera = reservas_de_promociones.primera
        aceptar_con_mercado_pago(navegador, primera)
        clave = str(la_orden(primera).clave_cobro)

        for nombre in ("estado_cobro", "cancelar_cobro", "simular_pago"):
            respuesta = navegador.post(
                reverse(f"ventas:{nombre}"),
                {"orden": clave, "resultado": "aprobado"},
                HTTP_HX_REQUEST="true",
            )
            assert ROTO_VENTA in texto(respuesta), nombre

        assert la_orden(primera).estado == "Pendiente"
        assert stock("TOR001") == 28
        assert estados()["RVA-00000001"] == "Pendiente"
        assert not Venta.objects.exists()

    def test_la_reserva_cambia_al_crear_la_orden(
        self, navegador, reloj, reservas_de_promociones, anuncios
    ):
        """[CP-1011]"""
        primera = reservas_de_promociones.primera
        crear = OrdenPago.crear_de_reserva

        def cancelada_justo_antes(usuario, reserva):
            # Otro usuario la cancela entre el control de la pantalla y la orden (D-514).
            Reserva.objects.get(pk=reserva.pk).cancelar()
            return crear(usuario, reserva)

        with patch.object(OrdenPago, "crear_de_reserva", cancelada_justo_antes):
            respuesta = aceptar_con_mercado_pago(navegador, primera)

        assert "la reserva ya está anulada." in texto(respuesta)
        assert respuesta.headers.get("HX-Refresh") is None
        assert FALLA not in texto(lista_de_reservas(navegador))
        assert anunciados(anuncios) == []
        assert not OrdenPago.objects.exists()
        assert stock("TOR001") == 30
