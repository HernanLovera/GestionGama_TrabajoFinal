"""
Pruebas del cobro con Mercado Pago (pasarela simulada) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la ventana del registro y el
webhook con el cliente de pruebas de Django, como lo harían el navegador y la
pasarela, y verifica lo que recibe cada uno y lo que queda registrado.

Fuentes: CU-76 (secuencia alternativa 6 y excepción 10), RF-12, RNF-17, el riesgo
R-02 y las decisiones del autor D-360 a D-365, D-366 a D-382 y D-390 a D-393.

Los nombres de las URL (estado_cobro, cancelar_cobro, simular_pago,
aviso_pasarela), de los campos (orden, resultado), de la configuración
(PASARELA_SIMULADA, MERCADOPAGO_WEBHOOK_SECRET, MERCADOPAGO_PLAZO_MINUTOS) y
del encabezado de la firma (X-Firma) se definen con estas pruebas. El aviso de la
pasarela es un POST con el cuerpo JSON {"orden": clave, "estado": ...} y la firma
HMAC-SHA256 del cuerpo, en hexadecimal.

La hora se congela en el martes 27/10/2026 a las 10:30 (hora local). La
reposición automática se simula (D-43).
"""

import hmac
import html
import json
import re
import uuid
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.usuarios.servicios import PERMISOS_PROVISORIOS
from apps.ventas.models import HistorialDescuento, OrdenPago, Venta

from .conftest import momento, nuevo_usuario, vender

AHORA = "2026-10-27 13:30:00"  # 10:30 en la hora local (UTC-3)
SECRETO = "secreto-de-prueba"
RECHAZO = "el pago fue rechazado. reintente o elija otro método de pago."
VENCIO = "el pago no se confirmó dentro del plazo. reintente o elija otro método de pago."
ROTO = "no se pudo leer la venta en curso. cárguela de nuevo."


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    assert respuesta.status_code == 200
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def pedir(navegador, nombre, **datos):
    """Un pedido de la ventana (HTMX): GET para abrirla, POST para las demás."""
    url = reverse(f"ventas:{nombre}")
    if nombre == "registrar_venta":
        return navegador.get(url, HTTP_HX_REQUEST="true")
    return navegador.post(url, datos, HTTP_HX_REQUEST="true")


def cargadas(respuesta):
    return [
        (codigo, Decimal(cantidad)) for codigo, cantidad in json.loads(respuesta.context["cargas"])
    ]


def cargar(navegador, *productos):
    respuesta = pedir(navegador, "registrar_venta")
    for codigo, cantidad in productos:
        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=respuesta.context["cargas"],
            codigo=codigo,
            cantidad=cantidad,
            metodo_de_pago="Mercado Pago",
        )
    return respuesta


def confirmar_con_mercado_pago(navegador, respuesta, comentario="Retira en mostrador"):
    return pedir(
        navegador,
        "confirmar_venta",
        cargas=respuesta.context["cargas"],
        metodo_de_pago="Mercado Pago",
        comentario=comentario,
    )


def firmar(cuerpo, secreto=SECRETO):
    return hmac.new(secreto.encode(), cuerpo, sha256).hexdigest()


def avisar(clave, estado, cuerpo=None, firma=None, **opciones):
    """
    El aviso de la pasarela al webhook: un POST sin sesión y con el control de
    CSRF activo, con el cuerpo JSON y su firma.
    """
    if cuerpo is None:
        cuerpo = json.dumps({"orden": str(clave), "estado": estado}).encode()
    pasarela = Client(enforce_csrf_checks=True, **opciones)
    encabezados = {} if firma is False else {"HTTP_X_FIRMA": firma or firmar(cuerpo)}
    return pasarela.post(
        reverse("ventas:aviso_pasarela"), cuerpo, content_type="application/json", **encabezados
    )


def en_el_campo(respuesta, formulario, campo, error):
    """
    El error está en el campo del formulario que recibe la plantilla y se ve en
    la ventana.
    """
    del_campo = respuesta.context[formulario].errors.get(campo, [])
    errores = [str(mensaje).lower() for mensaje in del_campo]
    return any(error in mensaje for mensaje in errores) and error in texto(respuesta)


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def la_orden():
    return OrdenPago.objects.get()


def mercado_pago_elegido(respuesta):
    return re.search(r'<option[^>]*value="Mercado Pago"[^>]*selected', respuesta.content.decode())


def vuelve_a_la_carga(respuesta, aviso=None):
    """La ventana volvió a la carga con lo cargado, Mercado Pago y el comentario."""
    visible = texto(respuesta)
    return (
        cargadas(respuesta) == [("TOR001", Decimal("2"))]
        and mercado_pago_elegido(respuesta) is not None
        and "retira en mostrador" in visible
        and (aviso is None or aviso in visible)
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reposicion():
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


@pytest.fixture(autouse=True)
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture(autouse=True)
def pasarela(settings):
    """La pasarela simulada, con la clave secreta del webhook y el plazo de 5 minutos."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = SECRETO
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


@pytest.fixture
def productos(productos_de_pantalla, datos_paquete):
    """TOR001 con "Primavera", CEM001F y LAT001 con "Liquidación látex" y sus lotes A y B."""
    latex = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Látex interior 4 L",
            cod_producto="LAT001",
            es_expirable=True,
            precio_compra=Decimal("100.00"),
            cant_stock=Decimal("16"),
        )
    )
    DescPorExpiracion.crear("Liquidación látex", 30, 5, latex).asociar_lotes(
        [(Decimal("6"), date(2026, 10, 30)), (Decimal("10"), date(2026, 12, 6))],
        fecha=date(2026, 10, 27),
    )
    return productos_de_pantalla


@pytest.fixture
def esperando(navegador, productos):
    """
    Se cargaron 2 unidades de TOR001, se eligió Mercado Pago con el comentario
    "Retira en mostrador" y se confirmó: la orden quedó pendiente (vence a las
    10:35) y TOR001 con 38. Devuelve la confirmación.
    """
    return confirmar_con_mercado_pago(navegador, cargar(navegador, ("TOR001", "2")))


@pytest.fixture
def clave(esperando):
    return str(la_orden().clave_cobro)


# ############################################################################
# 8. COBRO CON MERCADO PAGO — CU-76 secuencia alternativa 6, D-376 a D-382
# ############################################################################


class TestConfirmarConMercadoPago:
    def test_mercado_pago_se_puede_elegir(self, navegador, productos):
        """[CP-741]"""
        contenido = pedir(navegador, "registrar_venta").content.decode()

        assert re.search(r'<option[^>]*value="Mercado Pago"(?![^>]*disabled)[^>]*>', contenido)
        assert re.search(r'<option[^>]*value="Efectivo"(?![^>]*disabled)[^>]*>', contenido)

    def test_crea_la_orden_y_muestra_el_qr(self, navegador, ana, productos, anuncios):
        """[CP-742]"""
        respuesta = confirmar_con_mercado_pago(navegador, cargar(navegador, ("TOR001", "2")))
        contenido, visible = respuesta.content.decode(), texto(respuesta)

        orden = la_orden()
        assert (orden.estado, orden.usuario) == ("Pendiente", ana)
        assert orden.fecha_hora_vencimiento == momento(27, 10, 35)
        assert stock("TOR001") == 38
        assert "tornillo 6 mm 2 $ 224,00 20 % $ 358,40" in visible
        assert all(
            dato in visible
            for dato in (
                "mercado pago",
                "retira en mostrador",
                "qr simulado",
                "vence a las 10:35",
                "esperando el pago",
                "cancelar el cobro",
                "simular pago aprobado",
                "simular pago rechazado",
            )
        )
        assert "subtotal $ 448,00 descuentos $ 89,60 total $ 358,40" in visible
        qr = re.search(r'class="qr-simulado">(.*?)</div>', contenido, re.S).group(1)
        assert "$ 358,40" in qr

        # La consulta del estado y cada botón envían la clave de la orden.
        clave = str(orden.clave_cobro)
        consulta = re.search(r'<div[^>]*hx-trigger="every 3s"[^>]*>', contenido).group()
        assert reverse("ventas:estado_cobro") in consulta
        assert json.loads(re.search(r"hx-vals='([^']*)'", consulta).group(1)) == {"orden": clave}
        for boton, direccion, valores in (
            ("simular pago aprobado", "simular_pago", {"orden": clave, "resultado": "aprobado"}),
            ("simular pago rechazado", "simular_pago", {"orden": clave, "resultado": "rechazado"}),
            ("cancelar el cobro", "cancelar_cobro", {"orden": clave}),
        ):
            etiqueta = re.search(r"<button[^>]*>\s*" + boton, contenido, re.I).group()
            assert reverse(f"ventas:{direccion}") in etiqueta
            assert json.loads(re.search(r"hx-vals='([^']*)'", etiqueta).group(1)) == valores
        assert 'name="cobro_efectuado"' not in contenido
        assert "el cobro fue efectuado" not in visible
        assert not Venta.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize("caso", ["sin_productos", "comentario_largo", "sin_stock"])
    def test_una_venta_incompleta_no_crea_la_orden(self, navegador, ana, productos, caso):
        """[CP-743]"""
        cargada = (
            cargar(navegador) if caso == "sin_productos" else cargar(navegador, ("TOR001", "2"))
        )
        if caso == "sin_stock":
            vender(ana, [("TOR001", Decimal("39"))], momento(27, 10, 0))
        comentario = "x" * 201 if caso == "comentario_largo" else ""

        respuesta = confirmar_con_mercado_pago(navegador, cargada, comentario)

        campo, esperado = {
            "sin_productos": ("cargas", "cargue al menos un producto."),
            "comentario_largo": ("comentario", "el comentario admite hasta 200 caracteres."),
            "sin_stock": ("cargas", "hay 1"),
        }[caso]
        assert en_el_campo(respuesta, "form_confirmar_venta", campo, esperado)
        assert cargadas(respuesta) == cargadas(cargada)
        assert not OrdenPago.objects.exists()

    def test_sin_la_pasarela_simulada(self, navegador, productos, pasarela):
        """[CP-744]"""
        pasarela.PASARELA_SIMULADA = False
        respuesta = confirmar_con_mercado_pago(navegador, cargar(navegador, ("TOR001", "2")))
        visible = texto(respuesta)

        assert "qr simulado" in visible
        assert "simular pago aprobado" not in visible
        assert "simular pago rechazado" not in visible

        simulacion = pedir(
            navegador, "simular_pago", orden=str(la_orden().clave_cobro), resultado="aprobado"
        )

        assert simulacion.status_code == 404
        assert la_orden().estado == "Pendiente"
        assert not Venta.objects.exists()


class TestElResultadoDelCobro:
    @pytest.mark.parametrize("hora", [(10, 32, 0), (10, 34, 59)])
    def test_mientras_se_espera(self, navegador, reloj, clave, anuncios, hora):
        """[CP-745]"""
        hora_, minuto, segundo = hora
        reloj.move_to(momento(27, hora_, minuto) + timedelta(seconds=segundo))

        respuesta = pedir(navegador, "estado_cobro", orden=clave)

        assert respuesta.status_code == 204
        assert respuesta.content == b""
        assert la_orden().estado == "Pendiente"
        assert stock("TOR001") == 38
        assert anuncios == []

    def test_simular_el_pago_aprobado(self, navegador, reloj, ana, clave, anuncios):
        """[CP-746]"""
        reloj.move_to(momento(27, 10, 32))

        respuesta = pedir(navegador, "simular_pago", orden=clave, resultado="aprobado")

        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.estado, venta.usuario, venta.metodo_de_pago) == (
            "VTA-00000001",
            "Exitosa",
            ana,
            "Mercado Pago",
        )
        assert (venta.comentario, venta.precio_total, venta.fecha_hora) == (
            "Retira en mostrador",
            Decimal("358.40"),
            momento(27, 10, 32),
        )
        assert str(venta.clave_cobro) == clave
        assert la_orden().estado == "Aprobada"
        assert stock("TOR001") == 38
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert [(a["usuario"], a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            (ana, "Registro de venta", "Total $ 358,40 con Mercado Pago", True)
        ]
        assert "venta vta-00000001 registrada con éxito." in texto(
            navegador.get(reverse("ventas:ventas"))
        )

    def test_la_consulta_informa_el_aprobado_del_webhook(
        self, navegador, reloj, ana, clave, anuncios
    ):
        """[CP-747]"""
        reloj.move_to(momento(27, 10, 32))

        assert avisar(clave, "aprobado").status_code == 200
        assert Venta.objects.count() == 1
        assert len(anuncios) == 1

        respuesta = pedir(navegador, "estado_cobro", orden=clave)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert "venta vta-00000001 registrada con éxito." in texto(
            navegador.get(reverse("ventas:ventas"))
        )

    @pytest.mark.parametrize("por", ["simulacion", "webhook"])
    def test_pago_rechazado(self, navegador, clave, anuncios, por):
        """[CP-748]"""
        if por == "simulacion":
            respuesta = pedir(navegador, "simular_pago", orden=clave, resultado="rechazado")
        else:
            assert avisar(clave, "rechazado").status_code == 200
            respuesta = pedir(navegador, "estado_cobro", orden=clave)

        assert la_orden().estado == "Rechazada"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert vuelve_a_la_carga(respuesta, RECHAZO)
        assert anuncios == []

    def test_el_pago_no_se_confirma_dentro_del_plazo(self, navegador, reloj, clave, anuncios):
        """[CP-749]"""
        reloj.move_to(momento(27, 10, 35))

        respuesta = pedir(navegador, "estado_cobro", orden=clave)

        assert la_orden().estado == "Vencida"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert vuelve_a_la_carga(respuesta, VENCIO)
        assert anuncios == []

    def test_cancelar_el_cobro(self, navegador, clave, anuncios):
        """[CP-750]"""
        respuesta = pedir(navegador, "cancelar_cobro", orden=clave)

        assert la_orden().estado == "Cancelada"
        assert stock("TOR001") == 40
        assert vuelve_a_la_carga(respuesta)
        assert RECHAZO not in texto(respuesta) and VENCIO not in texto(respuesta)
        assert anuncios == []

    def test_cancelar_una_orden_aprobada(self, navegador, clave):
        """[CP-750]"""
        pedir(navegador, "simular_pago", orden=clave, resultado="aprobado")

        respuesta = pedir(navegador, "cancelar_cobro", orden=clave)

        assert la_orden().estado == "Aprobada"
        assert Venta.objects.count() == 1
        assert respuesta.headers.get("HX-Refresh") == "true"

    def test_cancelar_una_orden_rechazada(self, navegador, clave, anuncios):
        """[CP-750]"""
        avisar(clave, "rechazado")

        respuesta = pedir(navegador, "cancelar_cobro", orden=clave)

        assert la_orden().estado == "Rechazada"
        assert vuelve_a_la_carga(respuesta, RECHAZO)
        assert anuncios == []

    def test_cerrar_la_ventana_no_detiene_el_cobro(self, reloj, ana, clave, anuncios):
        """[CP-751]"""
        reloj.move_to(momento(27, 10, 33))

        respuesta = avisar(clave, "aprobado")

        assert respuesta.status_code == 200
        venta = Venta.objects.get()
        assert (venta.usuario, venta.precio_total) == (ana, Decimal("358.40"))
        assert [(a["usuario"], a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            (ana, "Registro de venta", "Total $ 358,40 con Mercado Pago", True)
        ]


class TestElWebhook:
    def test_aprobado_y_repetido(self, clave, anuncios):
        """[CP-752]"""
        primera = avisar(clave, "aprobado")
        segunda = avisar(clave, "aprobado")

        assert (primera.status_code, segunda.status_code) == (200, 200)
        assert Venta.objects.count() == 1
        assert HistorialDescuento.objects.count() == 1
        assert len(anuncios) == 1

    def test_aprobado_despues_del_rechazo(self, clave, anuncios):
        """[CP-752]"""
        assert avisar(clave, "rechazado").status_code == 200
        assert avisar(clave, "aprobado").status_code == 200

        assert la_orden().estado == "Rechazada"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert anuncios == []

    def test_aprobado_fuera_de_plazo(self, reloj, clave, anuncios):
        """[CP-752]"""
        reloj.move_to(momento(27, 10, 35))

        assert avisar(clave, "aprobado").status_code == 200

        assert la_orden().estado == "Vencida"
        assert stock("TOR001") == 40
        assert not Venta.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize(
        "caso", ["sin_firma", "no_hexadecimal", "otra_clave", "cuerpo_alterado", "clave_vacia"]
    )
    def test_rechaza_los_avisos_sin_una_firma_valida(self, clave, pasarela, anuncios, caplog, caso):
        """[CP-753]"""
        cuerpo = json.dumps({"orden": clave, "estado": "aprobado"}).encode()
        firma = {
            "sin_firma": False,
            "no_hexadecimal": "zzz",
            "otra_clave": firmar(cuerpo, "otra-clave"),
            "cuerpo_alterado": firmar(cuerpo),
            "clave_vacia": firmar(cuerpo, ""),
        }[caso]
        if caso == "cuerpo_alterado":
            cuerpo = cuerpo.replace(b'"aprobado"', b'"aprobado "')
        if caso == "clave_vacia":
            pasarela.MERCADOPAGO_WEBHOOK_SECRET = ""

        with caplog.at_level("WARNING"):
            respuesta = avisar(clave, "aprobado", cuerpo=cuerpo, firma=firma)

        assert respuesta.status_code == 403
        # El rechazo queda en el log de ventas (no alcanza el de Django, que registra todo 403).
        assert any(
            r.levelname == "WARNING" and r.name.startswith("apps.ventas") for r in caplog.records
        )
        assert la_orden().estado == "Pendiente"
        assert stock("TOR001") == 38
        assert not Venta.objects.exists()
        assert anuncios == []

    def test_sin_sesion_ni_token_y_solo_post(self, clave):
        """[CP-754]"""
        assert avisar(clave, "aprobado").status_code == 200
        assert Venta.objects.count() == 1

        respuesta = Client().get(reverse("ventas:aviso_pasarela"))

        assert respuesta.status_code == 405
        assert Venta.objects.count() == 1

    @pytest.mark.parametrize(
        "cuerpo, esperado",
        [
            (b"no es json", 400),
            (json.dumps({"estado": "aprobado"}).encode(), 400),
            (json.dumps({"orden": "{clave}", "estado": "pendiente"}).encode(), 400),
            (json.dumps({"orden": "abc", "estado": "aprobado"}).encode(), 400),
            (json.dumps({"orden": str(uuid.uuid4()), "estado": "aprobado"}).encode(), 404),
            (json.dumps([1, 2]).encode(), 400),
        ],
        ids=[
            "no_json",
            "sin_orden",
            "estado_desconocido",
            "orden_mal_formada",
            "sin_orden_guardada",
            "no_es_objeto",
        ],
    )
    def test_datos_invalidos(self, clave, anuncios, cuerpo, esperado):
        """[CP-755]"""
        cuerpo = cuerpo.replace(b"{clave}", clave.encode())

        respuesta = avisar(clave, None, cuerpo=cuerpo)

        assert respuesta.status_code == esperado
        assert la_orden().estado == "Pendiente"
        assert stock("TOR001") == 38
        assert not Venta.objects.exists()
        assert anuncios == []

    def test_el_monto_del_aviso_no_se_usa(self, clave):
        """[CP-755]"""
        cuerpo = json.dumps({"orden": clave, "estado": "aprobado", "total": "1.00"}).encode()

        respuesta = avisar(clave, None, cuerpo=cuerpo)

        assert respuesta.status_code == 200
        assert Venta.objects.get().precio_total == Decimal("358.40")


class TestAccesoAlCobro:
    @pytest.mark.parametrize("clave_ajena", ["de_otro_cajero", "sin_orden", "mal_formada"])
    def test_una_orden_que_no_es_del_cajero(self, navegador, esperando, clave_ajena):
        """[CP-756]"""
        bruno = nuevo_usuario("Bruno", "Díaz", "empleado")
        de_bruno = OrdenPago.crear(bruno, [("TOR001", Decimal("1"))], "")
        clave = {
            "de_otro_cajero": str(de_bruno.clave_cobro),
            "sin_orden": str(uuid.uuid4()),
            "mal_formada": "abc",
        }[clave_ajena]

        respuestas = [
            pedir(navegador, "estado_cobro", orden=clave),
            pedir(navegador, "cancelar_cobro", orden=clave),
            pedir(navegador, "simular_pago", orden=clave, resultado="aprobado"),
        ]

        for respuesta in respuestas:
            assert ROTO in texto(respuesta)
            assert cargadas(respuesta) == []
        assert set(OrdenPago.objects.values_list("estado", flat=True)) == {"Pendiente"}
        assert stock("TOR001") == 37
        assert not Venta.objects.exists()

    def test_sin_sesion(self, clave):
        """[CP-757]"""
        anonimo = Client()
        for nombre, datos in (
            ("estado_cobro", {"orden": clave}),
            ("cancelar_cobro", {"orden": clave}),
            ("simular_pago", {"orden": clave, "resultado": "aprobado"}),
        ):
            respuesta = anonimo.post(reverse(f"ventas:{nombre}"), datos)
            assert respuesta.status_code == 302
            assert reverse("usuarios:login") in respuesta.url
        assert la_orden().estado == "Pendiente"
        assert not Venta.objects.exists()

    def test_sin_el_permiso_de_registrar(self, navegador, clave):
        """[CP-757]"""
        with patch.dict(PERMISOS_PROVISORIOS, {"ventas.registrar_venta": set()}):
            respuestas = [
                pedir(navegador, "estado_cobro", orden=clave),
                pedir(navegador, "cancelar_cobro", orden=clave),
                pedir(navegador, "simular_pago", orden=clave, resultado="aprobado"),
            ]

        for respuesta in respuestas:
            assert "no tiene acceso para registrar ventas." in texto(respuesta)
        assert la_orden().estado == "Pendiente"
        assert not Venta.objects.exists()


class TestFallaInesperada:
    @pytest.mark.parametrize("por", ["simulacion", "webhook"])
    def test_una_falla_al_aprobar(self, navegador, ana, clave, anuncios, por):
        """[CP-758]"""
        with patch.object(
            HistorialDescuento,
            "registrar_entrada_desc",
            side_effect=RuntimeError("La base no responde"),
        ):
            if por == "simulacion":
                respuesta = pedir(navegador, "simular_pago", orden=clave, resultado="aprobado")
            else:
                respuesta = avisar(clave, "aprobado", raise_request_exception=False)

        if por == "simulacion":
            assert respuesta.headers.get("HX-Refresh") == "true"
            assert "no se pudo registrar la venta. intente nuevamente." in texto(
                navegador.get(reverse("ventas:ventas"))
            )
        else:
            assert respuesta.status_code == 500
        assert la_orden().estado == "Pendiente"
        assert not Venta.objects.exists()
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (ana, "Registro de venta", False)
        ]
