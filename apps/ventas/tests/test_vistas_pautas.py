"""
Pruebas de la corrección de las pautas en las pantallas de ventas: lo enviado se
controla con formularios, y la consulta del cobro no muestra la pantalla de
carga — Gestión Gama.

Pruebas de integración: cada una envía pedidos armados a mano (valores
desconocidos, un carácter nulo, códigos y claves ajenos, avisos alterados), como
lo haría alguien que no usa la pantalla, y verifica que no haya errores del
servidor y que todo siga funcionando igual.

Fuentes: RF-15, CU-76, CU-122, RNF-17 y las decisiones del autor D-482 a D-493
(con D-380, D-382, D-403).

Del código existente no se toma nada nuevo: los datos de las pantallas son los
de las pruebas de cada una (las ventas de CP-672, las reservas de CP-786, el
registro de CP-692 y el cobro de CP-747), y lo que la pantalla le entrega a la
plantilla (querystring, form_confirmar_venta, metodo_de_pago, comentario) es lo
que ya usaban.

Fronteras simuladas (D-43, D-493): la reposición automática; la fecha y la hora
del registro y del cobro se fijan; la pasarela es la simulada.
"""

import hmac
import html
import json
import re
from decimal import Decimal
from hashlib import sha256
from unittest.mock import patch
from urllib.parse import parse_qs

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.ventas.models import OrdenPago, Venta

URL = "ventas:ventas"
AHORA = "2026-10-27 13:30:00"  # 10:30 en la hora local (UTC-3)
SECRETO = "secreto-de-prueba"
NULO = "\x00"
TODAS = ["VTA-00000003", "VTA-00000002", "VTA-00000001"]
ROTO = "no se pudo leer la venta en curso. cárguela de nuevo."
RECHAZO = "el pago fue rechazado. reintente o elija otro método de pago."


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    assert respuesta.status_code == 200
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def lista(navegador, **parametros):
    """La lista, como al filtrar desde la pantalla (pedido de HTMX)."""
    return navegador.get(reverse(URL), parametros, HTTP_HX_REQUEST="true")


def codigos_de_ventas(respuesta):
    return [venta.cod_venta for venta in respuesta.context["ventas"]]


def enlaces_de_paginas(respuesta):
    """Los parámetros que llevan los enlaces de las páginas."""
    return parse_qs(respuesta.context["querystring"], keep_blank_values=True)


def pedir(navegador, nombre, **datos):
    """Un pedido de la ventana del registro (HTMX): GET para abrirla, POST para las demás."""
    url = reverse(f"ventas:{nombre}")
    if nombre == "registrar_venta":
        return navegador.get(url, HTTP_HX_REQUEST="true")
    return navegador.post(url, datos, HTTP_HX_REQUEST="true")


def cargadas(respuesta):
    """Lo cargado que devuelve la ventana, como pares (código, cantidad)."""
    return [
        (codigo, Decimal(cantidad)) for codigo, cantidad in json.loads(respuesta.context["cargas"])
    ]


def cargar(navegador, codigo, cantidad, metodo_de_pago="Efectivo", comentario=""):
    """Abre la ventana y agrega el producto, con el método y el comentario indicados."""
    respuesta = pedir(navegador, "registrar_venta")
    return pedir(
        navegador,
        "agregar_producto",
        cargas=respuesta.context["cargas"],
        codigo=codigo,
        cantidad=cantidad,
        metodo_de_pago=metodo_de_pago,
        comentario=comentario,
    )


def elegidos(respuesta):
    """El método de pago y el comentario que muestra la carga."""
    form = respuesta.context["form_confirmar_venta"]
    return form["metodo_de_pago"].value(), form["comentario"].value()


def firmar(cuerpo):
    return hmac.new(SECRETO.encode(), cuerpo, sha256).hexdigest()


def avisar(datos):
    """El aviso de la pasarela al webhook, firmado: un POST sin sesión, con el CSRF activo."""
    cuerpo = json.dumps(datos).encode()
    return Client(enforce_csrf_checks=True).post(
        reverse("ventas:aviso_pasarela"),
        cuerpo,
        content_type="application/json",
        HTTP_X_FIRMA=firmar(cuerpo),
    )


def esperar_el_pago(navegador):
    """Carga 2 unidades de TOR001 y confirma con Mercado Pago: devuelve la confirmación."""
    carga = cargar(navegador, "TOR001", "2", metodo_de_pago="Mercado Pago")
    return pedir(
        navegador,
        "confirmar_venta",
        cargas=carga.context["cargas"],
        metodo_de_pago="Mercado Pago",
        comentario="Retira en mostrador",
    )


def la_orden():
    return OrdenPago.objects.order_by("-pk").first()


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


@pytest.fixture
def reloj():
    """La fecha y la hora del registro y del cobro: martes 27/10/2026, 10:30 (hora local)."""
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def pasarela(settings):
    """La pasarela simulada, con la clave secreta del webhook y el plazo de 5 minutos."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = SECRETO
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


@pytest.fixture
def esperando(navegador, reloj, pasarela, productos_de_pantalla):
    """La orden de 2 unidades de TOR001 (total 358,40), pendiente. Devuelve la confirmación."""
    return esperar_el_pago(navegador)


# ############################################################################
# 13. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-482 a D-493
# ############################################################################


class TestFiltrosDeVentas:
    @pytest.mark.parametrize("filtro", ["estado", "cajero", "fecha", "metodo_de_pago", "q"])
    def test_un_filtro_que_no_se_puede_validar(self, navegador, ventas_de_pantalla, filtro):
        """[CP-938] paso 1"""
        respuesta = lista(navegador, **{filtro: f"Exitosa{NULO}"})

        assert respuesta.status_code == 200
        assert codigos_de_ventas(respuesta) == TODAS

    @pytest.mark.parametrize("pestana", ["compras", f"reservas{NULO}"])
    def test_una_pestana_desconocida(self, navegador, ventas_de_pantalla, pestana):
        """[CP-938] paso 2"""
        respuesta = navegador.get(reverse(URL), {"pestana": pestana})

        assert respuesta.status_code == 200
        assert respuesta.context["pestana"] == "ventas"
        assert codigos_de_ventas(respuesta) == TODAS

    def test_las_paginas_de_ventas_llevan_solo_lo_validado(self, navegador, ventas_de_pantalla):
        """[CP-939]"""
        respuesta = lista(navegador, estado="Exitosa", q="  VTA  ", x="1", page="1")
        enlaces = enlaces_de_paginas(respuesta)
        assert enlaces.pop("pestana", ["ventas"]) == ["ventas"]
        assert enlaces == {"estado": ["Exitosa"], "q": ["VTA"]}

        respuesta = lista(navegador, estado=f"Exitosa{NULO}")
        enlaces = enlaces_de_paginas(respuesta)
        assert enlaces.pop("pestana", ["ventas"]) == ["ventas"]
        assert enlaces == {}

    def test_las_paginas_de_reservas_llevan_solo_lo_validado(self, navegador, reservas_de_pantalla):
        """[CP-940]"""
        respuesta = navegador.get(
            reverse(URL), {"pestana": "reservas", "estado": "Pendiente", "x": "1", "page": "1"}
        )
        assert enlaces_de_paginas(respuesta) == {"pestana": ["reservas"], "estado": ["Pendiente"]}

        respuesta = navegador.get(reverse(URL), {"pestana": "reservas", "estado": "Vencida"})
        assert [reserva.cod_reserva for reserva in respuesta.context["reservas"]] == []
        assert enlaces_de_paginas(respuesta) == {"pestana": ["reservas"]}


class TestRegistroConDatosAlterados:
    def test_quitar_un_producto_con_datos_alterados(self, navegador, reloj, productos_de_pantalla):
        """[CP-941]"""
        carga = cargar(navegador, "TOR001", "2")

        for codigo in ("TOR009", f"TOR001{NULO}"):
            respuesta = pedir(
                navegador, "quitar_producto", cargas=carga.context["cargas"], codigo=codigo
            )
            assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
            assert ROTO not in texto(respuesta)

        respuesta = pedir(
            navegador, "quitar_producto", cargas=carga.context["cargas"], codigo="TOR001"
        )
        assert cargadas(respuesta) == []

    def test_el_metodo_y_el_comentario_al_volver_a_mostrar_la_carga(
        self, navegador, reloj, productos_de_pantalla
    ):
        """[CP-942]"""
        respuesta = cargar(
            navegador,
            "TOR001",
            "2",
            metodo_de_pago="Mercado Pago",
            comentario="  Paga con transferencia  ",
        )
        assert elegidos(respuesta) == ("Mercado Pago", "Paga con transferencia")

        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=respuesta.context["cargas"],
            codigo="TOR001",
            cantidad="1",
            metodo_de_pago="Bitcoin",
            comentario="Paga con transferencia",
        )
        assert elegidos(respuesta)[0] == "Efectivo"

        cargas = respuesta.context["cargas"]
        respuesta = pedir(
            navegador,
            "quitar_producto",
            cargas=cargas,
            codigo="TOR001",
            metodo_de_pago=f"Mercado Pago{NULO}",
            comentario=f"Paga{NULO}",
        )
        assert elegidos(respuesta) == ("Efectivo", "")

        respuesta = pedir(
            navegador,
            "volver_venta",
            cargas=cargas,
            metodo_de_pago="Mercado Pago",
            comentario="Paga con transferencia",
        )
        assert elegidos(respuesta) == ("Mercado Pago", "Paga con transferencia")

    def test_cancelar_lleva_el_metodo_y_el_comentario_controlados(
        self, navegador, reloj, productos_de_pantalla
    ):
        """[CP-943]"""
        carga = cargar(navegador, "TOR001", "2")

        respuesta = pedir(
            navegador,
            "cancelar_venta",
            cargas=carga.context["cargas"],
            metodo_de_pago="Bitcoin",
            comentario="  Paga con transferencia  ",
        )

        assert respuesta.status_code == 200
        assert respuesta.context["metodo_de_pago"] == "Efectivo"
        assert respuesta.context["comentario"] == "Paga con transferencia"


class TestCobroConDatosAlterados:
    def test_una_clave_de_orden_que_no_se_puede_leer(self, navegador, esperando):
        """[CP-944]"""
        pedidos = [
            ("estado_cobro", {"orden": "no-es-una-clave"}),
            ("cancelar_cobro", {"orden": f"{la_orden().clave_cobro}{NULO}"}),
            ("simular_pago", {"resultado": "aprobado"}),
        ]
        for nombre, datos in pedidos:
            respuesta = pedir(navegador, nombre, **datos)
            assert ROTO in texto(respuesta), nombre
            assert cargadas(respuesta) == [], nombre
            assert la_orden().estado == "Pendiente", nombre
        assert not Venta.objects.exists()

    def test_un_resultado_desconocido_en_la_simulacion(self, navegador, esperando):
        """[CP-945]"""
        for resultado in ("quizás", f"aprobado{NULO}"):
            if la_orden().estado != "Pendiente":
                esperar_el_pago(navegador)
            orden = la_orden()

            respuesta = pedir(
                navegador, "simular_pago", orden=str(orden.clave_cobro), resultado=resultado
            )

            orden.refresh_from_db()
            assert orden.estado == "Rechazada", resultado
            assert RECHAZO in texto(respuesta), resultado
        assert not Venta.objects.exists()

    def test_un_aviso_de_la_pasarela_con_datos_alterados(self, esperando):
        """[CP-946]"""
        clave = str(la_orden().clave_cobro)
        for datos in (
            {"orden": f"{clave}{NULO}", "estado": "aprobado"},
            {"orden": 123, "estado": "aprobado"},
            {"orden": clave, "estado": f"aprobado{NULO}"},
        ):
            assert avisar(datos).status_code == 400, datos
            assert la_orden().estado == "Pendiente", datos

        respuesta = avisar({"orden": clave, "estado": "aprobado", "monto": 1})

        assert respuesta.status_code == 200
        assert Venta.objects.get().precio_total == Decimal("358.40")

    def test_la_consulta_cada_3_segundos_sin_la_pantalla_de_carga(self, esperando):
        """[CP-947]"""
        consulta = re.search(
            r'<[a-z]+\b[^>]*hx-trigger="every 3s"[^>]*>', esperando.content.decode()
        )

        assert consulta is not None
        assert "data-sin-carga" in consulta.group(0)
