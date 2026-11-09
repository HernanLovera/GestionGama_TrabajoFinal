"""
Pruebas de la confirmación de una reserva desde la pestaña de reservas (paso
10c de ventas) — Gestión Gama.

Pruebas de integración: cada una usa la pestaña de reservas y la ventana de la
confirmación con el cliente de pruebas de Django, como lo haría el navegador
(pedidos de HTMX), y verifica lo que se muestra, lo que queda registrado y lo
que se anuncia.

Fuentes: CU-80, CO-90 a CO-92, el DSS de CU-80 y las decisiones del autor D-504
a D-511 (con D-402 y D-404).

La confirmación tiene una dirección por paso, con el id de la reserva (D-510):
  confirmar_reserva                GET   "Confirmar": la ventana
  cobro_confirmacion_reserva       POST  "Aceptar": la confirmación del cobro
  volver_confirmacion_reserva      POST  "Volver": la ventana otra vez
  aplicar_confirmacion_reserva     POST  "Confirmar cobro": registra

Fronteras simuladas (D-513): la reposición automática; la fecha y la hora se
fijan (martes 10/11/2026, 10:00); el guardado de la venta, para la falla
inesperada; los permisos se quitan con la respuesta provisoria. Lo que otro
usuario cambia en el medio, envolviendo la confirmación real (D-514).
"""

import html
import logging
import re
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.inventario.models import Producto
from apps.usuarios.servicios import PERMISOS_PROVISORIOS
from apps.ventas.models import Reserva, Venta

from .conftest import en_noviembre, sin_avisos_de_promocion

SIN_PERMISO = {"ventas.gestionar_reservas": {"gerente"}}
SIN_STOCK = "no hay stock suficiente para confirmar la reserva."
OBSOLETA = 'la reserva rva-00000001 se canceló: el descuento "verano" dejó de estar vigente.'
METODO = "seleccione un método de pago."


# ---------------------------------------------------------------------------- ayudas


def direccion(nombre, pk):
    return reverse(f"ventas:{nombre}", args=[pk])


def abrir(navegador, pk):
    return navegador.get(direccion("confirmar_reserva", pk), HTTP_HX_REQUEST="true")


def enviar(navegador, nombre, pk, **datos):
    return navegador.post(direccion(nombre, pk), datos, HTTP_HX_REQUEST="true")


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
    return encontrado.group(0)


def lista_de_reservas(navegador):
    return navegador.get(reverse("ventas:ventas"), {"pestana": "reservas"})


def estados():
    return dict(Reserva.objects.values_list("cod_reserva", "estado"))


def metodo_elegido(respuesta):
    """El método de pago elegido en el selector y si Mercado Pago está deshabilitado."""
    contenido = respuesta.content.decode()
    efectivo = re.search(r'<option[^>]*value="Efectivo"[^>]*>', contenido)
    mercado_pago = re.search(r'<option[^>]*value="Mercado Pago"[^>]*>', contenido)
    return (
        efectivo is not None and "selected" in efectivo.group(0),
        mercado_pago is not None and "disabled" in mercado_pago.group(0),
    )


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


# ############################################################################
# 15. CONFIRMAR UNA RESERVA — CU-80, D-509 a D-511
# ############################################################################


@pytest.mark.django_db
class TestConfirmarUnaReserva:
    def test_el_boton_confirmar_y_el_permiso(self, navegador, reloj, reservas_de_promociones):
        """[CP-973]"""
        datos = reservas_de_promociones
        pendientes = (datos.primera, datos.segunda, datos.tercera)
        contenido = lista_de_reservas(navegador).content.decode()
        for reserva in pendientes:
            assert direccion("confirmar_reserva", reserva.pk) in contenido
            assert direccion("cancelar_reserva", reserva.pk) in contenido

        with patch.dict(PERMISOS_PROVISORIOS, SIN_PERMISO):
            contenido = lista_de_reservas(navegador).content.decode()
        for reserva in pendientes:
            assert direccion("confirmar_reserva", reserva.pk) not in contenido
            assert direccion("cancelar_reserva", reserva.pk) not in contenido

    def test_la_ventana_de_la_confirmacion(
        self, navegador, reloj, reservas_de_promociones, anuncios
    ):
        """[CP-974]"""
        respuesta = abrir(navegador, reservas_de_promociones.primera.pk)
        visible = texto(respuesta)

        assert respuesta.status_code == 200
        assert "confirmar reserva" in visible
        assert "rva-00000001" in visible and "carlos benítez" in visible
        assert "caja de tornillos 6x40 tor001 2 $ 2.240,00 20 % $ 3.584,00" in visible
        assert "$ 4.480,00" in visible and "− $ 896,00" in visible
        assert re.search(r"precio total \$ 3.584,00", visible)
        assert metodo_elegido(respuesta) == (True, False)
        aceptar = boton(respuesta, "Aceptar")
        assert (
            direccion("cobro_confirmacion_reserva", reservas_de_promociones.primera.pk) in aceptar
        )
        assert re.search(
            r'<button[^>]*onclick="cerrarmodal\(\)"[^>]*>\s*cancelar\s*</button>',
            respuesta.content.decode().lower(),
        )
        assert set(estados().values()) == {"Pendiente"}
        assert anuncios == []

    def test_aceptar_pide_el_cobro_y_volver_regresa(
        self, navegador, reloj, reservas_de_promociones
    ):
        """[CP-975]"""
        pk = reservas_de_promociones.primera.pk
        respuesta = enviar(navegador, "cobro_confirmacion_reserva", pk, metodo_de_pago="Efectivo")
        visible = texto(respuesta)
        assert "el cobro fue efectuado" in visible
        contenido = respuesta.content.decode()
        casilla = re.search(r'<input[^>]*type="checkbox"[^>]*>', contenido).group(0)
        assert 'name="cobro_efectuado"' in casilla
        # Marcar la casilla habilita "Confirmar cobro".
        assert "getElementById('confirmar-cobro-reserva').disabled = !this.checked" in casilla
        confirmar_cobro = boton(respuesta, "Confirmar cobro")
        assert 'id="confirmar-cobro-reserva"' in confirmar_cobro
        assert re.search(r"\sdisabled[\s>]", confirmar_cobro), confirmar_cobro
        assert 'hx-disabled-elt="this"' in confirmar_cobro
        assert direccion("aplicar_confirmacion_reserva", pk) in confirmar_cobro
        assert 'hx-include="#form-confirmar-reserva"' in confirmar_cobro
        assert re.search(
            r'<form id="form-confirmar-reserva"[^>]*>.*'
            r'<input type="hidden" name="metodo_de_pago" value="Efectivo">.*</form>',
            contenido,
            re.S,
        )
        assert direccion("volver_confirmacion_reserva", pk) in boton(respuesta, "Volver")
        assert not Venta.objects.exists()

        respuesta = enviar(navegador, "volver_confirmacion_reserva", pk, metodo_de_pago="Efectivo")
        assert "confirmar reserva" in texto(respuesta)
        assert metodo_elegido(respuesta) == (True, False)

        # Mercado Pago se puede elegir desde el paso 10d (CP-1000).
        for metodo in ("Bitcoin",):
            respuesta = enviar(navegador, "cobro_confirmacion_reserva", pk, metodo_de_pago=metodo)
            assert METODO in texto(respuesta), metodo
            assert "el cobro fue efectuado" not in texto(respuesta), metodo
        respuesta = enviar(navegador, "cobro_confirmacion_reserva", pk)
        assert METODO in texto(respuesta)
        assert "el cobro fue efectuado" not in texto(respuesta)
        assert not Venta.objects.exists()

    def test_confirmar_el_cobro_registra_la_venta(
        self, navegador, reloj, ana, reservas_de_promociones, anuncios
    ):
        """[CP-976]"""
        pk = reservas_de_promociones.primera.pk
        respuesta = enviar(navegador, "aplicar_confirmacion_reserva", pk, metodo_de_pago="Efectivo")
        assert "confirme que el cobro fue efectuado." in texto(respuesta)
        assert not Venta.objects.exists()

        respuesta = enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            pk,
            metodo_de_pago="Efectivo",
            cobro_efectuado="on",
        )

        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get()
        assert venta.cod_venta == "VTA-00000001"
        assert estados()["RVA-00000001"] == "Confirmada"
        assert "reserva rva-00000001 confirmada: venta vta-00000001 registrada con éxito." in texto(
            lista_de_reservas(navegador)
        )
        assert [
            (a["usuario"], a["operacion"], a["detalle"], a["exito"])
            for a in anuncios
            if a["operacion"] == "Confirmación de reserva"
        ] == [(ana, "Confirmación de reserva", "RVA-00000001 (venta VTA-00000001)", True)]

    def test_lo_que_impide_confirmar(self, navegador, reloj, ana, reservas_de_promociones):
        """[CP-977]"""
        datos = reservas_de_promociones
        assert "la reserva no existe." in texto(abrir(navegador, 999999))

        Reserva.objects.get(pk=datos.tercera.pk).cancelar()
        assert "la reserva ya está anulada." in texto(abrir(navegador, datos.tercera.pk))

        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("1"))
        assert f"{SIN_STOCK} tor001: hay 1." in texto(abrir(navegador, datos.primera.pk))
        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("30"))

        # La sesión dura 2 horas: se vuelve a iniciar después de cada salto.
        reloj.move_to(en_noviembre(11, 10))
        navegador.force_login(ana)
        assert "confirmar reserva" in texto(abrir(navegador, datos.primera.pk))
        reloj.move_to(en_noviembre(12, 10))
        navegador.force_login(ana)
        respuesta = enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            datos.primera.pk,
            metodo_de_pago="Efectivo",
            cobro_efectuado="on",
        )
        assert OBSOLETA in texto(respuesta)
        assert estados()["RVA-00000001"] == "Anulada"
        assert not Venta.objects.exists()

    def test_acceso_a_la_confirmacion(self, navegador, reloj, reservas_de_promociones):
        """[CP-978]"""
        pk = reservas_de_promociones.primera.pk
        sin_sesion = Client()
        respuesta = sin_sesion.get(direccion("confirmar_reserva", pk))
        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))
        for nombre in (
            "cobro_confirmacion_reserva",
            "volver_confirmacion_reserva",
            "aplicar_confirmacion_reserva",
        ):
            respuesta = sin_sesion.post(direccion(nombre, pk), {"metodo_de_pago": "Efectivo"})
            assert respuesta.status_code == 302, nombre
            assert respuesta.url.startswith(reverse("usuarios:login")), nombre

        with patch.dict(PERMISOS_PROVISORIOS, SIN_PERMISO):
            respuestas = [abrir(navegador, pk)] + [
                enviar(navegador, nombre, pk, metodo_de_pago="Efectivo", cobro_efectuado="on")
                for nombre in (
                    "cobro_confirmacion_reserva",
                    "volver_confirmacion_reserva",
                    "aplicar_confirmacion_reserva",
                )
            ]
        for respuesta in respuestas:
            assert "no tiene acceso para gestionar reservas." in texto(respuesta)
        assert not Venta.objects.exists()

    def test_falla_inesperada_al_confirmar(
        self, navegador, reloj, reservas_de_promociones, anuncios, caplog
    ):
        """[CP-979]"""
        pk = reservas_de_promociones.primera.pk
        with (
            patch.object(Venta, "save", side_effect=DatabaseError("conexión perdida")),
            caplog.at_level(logging.ERROR),
        ):
            respuesta = enviar(
                navegador,
                "aplicar_confirmacion_reserva",
                pk,
                metodo_de_pago="Efectivo",
                cobro_efectuado="on",
            )

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert "no se pudo confirmar la reserva. intente nuevamente." in texto(
            lista_de_reservas(navegador)
        )
        assert estados()["RVA-00000001"] == "Pendiente"
        assert not Venta.objects.exists()
        assert Producto.objects.get(cod_producto="TOR001").cant_stock == Decimal("30")
        assert [
            (a["operacion"], a["detalle"], a["exito"])
            for a in anuncios
            if a["operacion"] == "Confirmación de reserva"
        ] == [("Confirmación de reserva", "RVA-00000001", False)]
        # La falla queda en el registro del sistema.
        assert [
            registro.getMessage()
            for registro in caplog.records
            if registro.levelno == logging.ERROR
        ] == ["No se pudo confirmar la reserva RVA-00000001."]

    def test_datos_alterados_al_confirmar(self, navegador, reloj, reservas_de_promociones):
        """[CP-980]"""
        datos = reservas_de_promociones
        respuesta = enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            datos.primera.pk,
            metodo_de_pago="Efectivo",
            cobro_efectuado="on",
            precio_total="1.00",
            cliente="999",
            items="[]",
        )
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get()
        assert (venta.precio_total, venta.cliente) == (Decimal("3584.00"), datos.carlos)

        respuesta = enviar(
            navegador, "cobro_confirmacion_reserva", datos.tercera.pk, metodo_de_pago="Efectivo\x00"
        )
        assert respuesta.status_code == 200
        assert METODO in texto(respuesta)

        respuesta = enviar(
            navegador,
            "aplicar_confirmacion_reserva",
            datos.tercera.pk,
            metodo_de_pago="Mercado Pago",
            cobro_efectuado="on",
        )
        assert METODO in texto(respuesta)
        assert "el cobro fue efectuado" not in texto(respuesta)
        assert estados()["RVA-00000003"] == "Pendiente"
        assert Venta.objects.count() == 1

    def test_aceptar_y_volver_vuelven_a_controlar(self, navegador, reloj, reservas_de_promociones):
        """[CP-987]"""
        datos = reservas_de_promociones
        Producto.objects.filter(cod_producto="TOR001").update(cant_stock=Decimal("1"))
        respuesta = enviar(
            navegador, "cobro_confirmacion_reserva", datos.primera.pk, metodo_de_pago="Efectivo"
        )
        assert f"{SIN_STOCK} tor001: hay 1." in texto(respuesta)
        assert "el cobro fue efectuado" not in texto(respuesta)

        with sin_avisos_de_promocion():
            datos.vencimiento.asociar_lotes(
                [
                    (Decimal("10"), date(2026, 11, 12)),
                    (Decimal("1"), date(2026, 11, 15)),
                    (Decimal("49"), date(2026, 12, 30)),
                ],
                fecha=date(2026, 11, 10),
            )
        respuesta = enviar(
            navegador, "volver_confirmacion_reserva", datos.tercera.pk, metodo_de_pago="Efectivo"
        )
        assert f"{SIN_STOCK} lat004: el lote del 15/11/2026 tiene 1." in texto(respuesta)
        assert "método de pago" not in texto(respuesta)
        assert not Venta.objects.exists()

    def test_la_reserva_cambia_al_registrar(
        self, navegador, reloj, reservas_de_promociones, anuncios
    ):
        """[CP-988]"""
        pk = reservas_de_promociones.primera.pk
        confirmar = Reserva.confirmar

        def cancelada_justo_antes(reserva, *args, **kwargs):
            # Otro usuario la cancela entre el control de la pantalla y el registro (D-514).
            Reserva.objects.get(pk=reserva.pk).cancelar()
            return confirmar(reserva, *args, **kwargs)

        with patch.object(Reserva, "confirmar", cancelada_justo_antes):
            respuesta = enviar(
                navegador,
                "aplicar_confirmacion_reserva",
                pk,
                metodo_de_pago="Efectivo",
                cobro_efectuado="on",
            )

        assert "la reserva ya está anulada." in texto(respuesta)
        assert respuesta.headers.get("HX-Refresh") is None
        assert "no se pudo confirmar la reserva" not in texto(lista_de_reservas(navegador))
        assert [a for a in anuncios if a["operacion"] == "Confirmación de reserva"] == []
        assert not Venta.objects.exists()
