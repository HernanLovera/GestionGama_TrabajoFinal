"""
Pruebas de la ventana del registro de una venta en efectivo (CU-76) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la ventana con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el
usuario y lo que queda registrado.

Fuentes: CU-76, RF-12, RF-14 y las decisiones del autor D-303, D-308, D-331,
D-334, D-353, D-359, D-360 a D-365 y D-390 a D-395.

Los nombres de las URL (registrar_venta, agregar_producto, quitar_producto,
confirmar_venta, volver_venta, cancelar_venta, cobrar_venta), de los campos
(cargas, cantidad, codigo, metodo_de_pago, comentario, comprobante,
cobro_efectuado) y de los datos que la ventana entrega a la plantilla (cargas,
comprobante) se definen con estas pruebas. "cargas" es el texto del campo oculto
con lo cargado, tal como lo reenvía el navegador. Los formularios llegan a la
plantilla como form_agregar_producto, form_confirmar_venta y form_cobro (D-393):
cada error se busca en su campo y en el texto de la ventana.

El registro usa el momento actual: la fecha y la hora se fijan en el martes
27/10/2026 a las 10:30 (hora local). Los permisos no se simulan, salvo para
quitarle a la empleada el de registrar ventas, como en descuentos. La reposición
automática se simula (D-43).
"""

import html
import json
import re
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import OrdenPago, Venta
from apps.usuarios.tests.ayudantes import rol_sin_permiso

from .conftest import momento, vender

AHORA = "2026-10-27 13:30:00"  # 10:30 en la hora local (UTC-3)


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
    """Lo cargado que devuelve la ventana, como pares (código, cantidad)."""
    return [
        (codigo, Decimal(cantidad)) for codigo, cantidad in json.loads(respuesta.context["cargas"])
    ]


def cargar(navegador, *productos, metodo_de_pago="Efectivo", comentario=""):
    """Agrega los productos (código, cantidad) uno tras otro y devuelve la última respuesta."""
    respuesta = pedir(navegador, "registrar_venta")
    for codigo, cantidad in productos:
        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=respuesta.context["cargas"],
            codigo=codigo,
            cantidad=cantidad,
            metodo_de_pago=metodo_de_pago,
            comentario=comentario,
        )
    return respuesta


def confirmar(navegador, respuesta, metodo_de_pago="Efectivo", comentario=""):
    """Confirma la venta cargada en la respuesta."""
    return pedir(
        navegador,
        "confirmar_venta",
        cargas=respuesta.context["cargas"],
        metodo_de_pago=metodo_de_pago,
        comentario=comentario,
    )


def cobrar(navegador, confirmacion, casilla=True, comprobante=None):
    """Confirma el cobro del comprobante de la confirmación."""
    datos = {"comprobante": comprobante or confirmacion.context["comprobante"]}
    if casilla:
        datos["cobro_efectuado"] = "on"
    return pedir(navegador, "cobrar_venta", **datos)


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def en_el_campo(respuesta, formulario, campo, error):
    """
    El error está en el campo del formulario que recibe la plantilla y se ve en
    la ventana.
    """
    del_campo = respuesta.context[formulario].errors.get(campo, [])
    errores = [str(mensaje).lower() for mensaje in del_campo]
    return any(error in mensaje for mensaje in errores) and error in texto(respuesta)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reposicion():
    """La reposición automática (módulo de pedidos), simulada."""
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


@pytest.fixture(autouse=True)
def reloj():
    """La fecha y la hora de referencia: martes 27/10/2026, 10:30 (hora local)."""
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def productos(productos_de_pantalla, datos_paquete):
    """
    TOR001 (224,00, stock 40) con "Primavera" (20 %), CEM001F (89,60 el kg, 50 kg)
    y LAT001 (224,00, stock 16) con "Liquidación látex" (30 %, 5 días): lote A de
    6 (vence el 30/10/2026) y lote B de 10 (vence el 06/12/2026).
    """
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
    DescPorExpiracion.crear("Liquidación látex", 30, 5, latex).producto.cargar_lotes(
        [(Decimal("6"), date(2026, 10, 30)), (Decimal("10"), date(2026, 12, 6))],
        fecha=date(2026, 10, 27),
    )
    return productos_de_pantalla


@pytest.fixture
def sin_permiso_de_registrar(ana):
    """La empleada conserva el permiso de ver las ventas, pero no el de registrarlas."""
    ana.roles.set([rol_sin_permiso("ventas.registrar_venta")])


# ############################################################################
# 7. REGISTRAR UNA VENTA — CU-76, D-360 a D-365
# ############################################################################


class TestRegistrarUnaVenta:
    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_registrar_segun_el_permiso(self, request, navegador, productos, con_permiso):
        """[CP-689]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_registrar")

        contenido = navegador.get(reverse("ventas:ventas")).content.decode()

        assert (reverse("ventas:registrar_venta") in contenido) is con_permiso
        assert ("Registrar venta" in contenido) is con_permiso

    def test_sin_el_permiso_de_registrar(
        self, navegador, productos, sin_permiso_de_registrar, anuncios
    ):
        """[CP-690]"""
        cargas = json.dumps([["TOR001", "2"]])
        respuestas = [
            pedir(navegador, "registrar_venta"),
            pedir(navegador, "agregar_producto", cargas="[]", codigo="TOR001", cantidad="1"),
            pedir(navegador, "quitar_producto", cargas=cargas, codigo="TOR001"),
            pedir(navegador, "confirmar_venta", cargas=cargas, metodo_de_pago="Efectivo"),
            pedir(navegador, "volver_venta", cargas=cargas, metodo_de_pago="Efectivo"),
            pedir(navegador, "cancelar_venta", cargas=cargas),
            pedir(navegador, "cobrar_venta", comprobante="x", cobro_efectuado="on"),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso para registrar ventas." in texto(respuesta)
        assert not Venta.objects.exists()
        assert stock("TOR001") == 40
        assert anuncios == []

    def test_la_ventana_empieza_vacia(self, navegador, productos):
        """[CP-691]"""
        respuesta = pedir(navegador, "registrar_venta")
        contenido, visible = respuesta.content.decode(), texto(respuesta)

        assert json.loads(respuesta.context["cargas"]) == []
        assert re.search(r'name="cantidad"[^>]*value="1"|value="1"[^>]*name="cantidad"', contenido)
        assert 'name="codigo"' in contenido
        assert re.search(r'<option[^>]*value="Mercado Pago"(?![^>]*disabled)[^>]*>', contenido)
        assert re.search(r'<option[^>]*value="Efectivo"(?![^>]*disabled)', contenido)
        assert 'name="comentario"' in contenido
        assert all(
            dato in visible
            for dato in ("agregar", "efectivo", "mercado pago", "confirmar venta", "cancelar")
        )
        assert visible.count("$ 0,00") >= 3
        assert set(respuesta.context["form_agregar_producto"].fields) == {
            "cantidad",
            "codigo",
            "cargas",
        }
        assert set(respuesta.context["form_confirmar_venta"].fields) == {
            "metodo_de_pago",
            "comentario",
            "cargas",
        }

    def test_agregar_un_producto(self, navegador, productos):
        """[CP-692]"""
        respuesta = cargar(navegador, ("TOR001", "2"))
        visible = texto(respuesta)

        assert "tornillo 6 mm tor001 2 $ 224,00 20 % $ 358,40" in visible
        assert all(importe in visible for importe in ("$ 448,00", "$ 89,60", "$ 358,40"))
        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        contenido = respuesta.content.decode()
        assert re.search(r'name="cantidad"[^>]*value="1"|value="1"[^>]*name="cantidad"', contenido)
        assert not Venta.objects.exists()

    def test_escanear_varias_veces_suma(self, navegador, productos):
        """[CP-693]"""
        tornillos = cargar(navegador, ("TOR001", "1"), ("TOR001", "1"), ("TOR001", "1"))
        con_coma = cargar(navegador, ("CEM001F", "1"), ("CEM001F", "2,5"))
        con_punto = cargar(navegador, ("CEM001F", "1"), ("CEM001F", "2.5"))

        assert cargadas(tornillos) == [("TOR001", Decimal("3"))]
        assert "tor001 3 $ 224,00 20 % $ 537,60" in texto(tornillos)
        for cemento in (con_coma, con_punto):
            assert cargadas(cemento) == [("CEM001F", Decimal("3.5"))]
            assert "cem001f 3,5 $ 89,60 — $ 313,60" in texto(cemento)

    def test_un_producto_en_dos_renglones(self, navegador, productos):
        """[CP-694]"""
        visible = texto(cargar(navegador, ("LAT001", "10")))

        assert "látex interior 4 l lat001 6 $ 224,00 30 % $ 940,80" in visible
        assert "látex interior 4 l lat001 4 $ 224,00 — $ 896,00" in visible
        assert "$ 1.836,80" in visible

    @pytest.mark.parametrize(
        "codigo, cantidad, error",
        [
            ("XYZ999", "1", "el producto no fue encontrado."),
            ("TOR001", "0", "la cantidad debe ser mayor a 0."),
            ("TOR001", "1.5", "la cantidad de este producto debe ser entera."),
            ("CEM001F", "2.555", "la cantidad admite hasta dos decimales."),
            ("TOR001", "39", "no hay stock suficiente: hay 40"),
        ],
    )
    def test_un_producto_que_no_se_puede_agregar(
        self, navegador, productos, codigo, cantidad, error
    ):
        """[CP-695]"""
        antes = cargar(navegador, ("TOR001", "2"))

        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=antes.context["cargas"],
            codigo=codigo,
            cantidad=cantidad,
            metodo_de_pago="Efectivo",
        )

        assert en_el_campo(respuesta, "form_agregar_producto", "codigo", error)
        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert "tor001 2 $ 224,00 20 % $ 358,40" in texto(respuesta)

    def test_quitar_un_producto(self, navegador, productos):
        """[CP-696]"""
        antes = cargar(navegador, ("TOR001", "2"), ("LAT001", "10"))

        sin_latex = pedir(
            navegador, "quitar_producto", cargas=antes.context["cargas"], codigo="LAT001"
        )
        vacia = pedir(
            navegador, "quitar_producto", cargas=sin_latex.context["cargas"], codigo="TOR001"
        )

        assert cargadas(sin_latex) == [("TOR001", Decimal("2"))]
        assert "lat001" not in texto(sin_latex)
        assert cargadas(vacia) == []
        assert "tor001" not in texto(vacia)
        assert "$ 0,00" in texto(vacia)

    @pytest.mark.parametrize(
        "cargas",
        ["abc", json.dumps([["TOR001", "dos"]]), json.dumps([["TOR001"]])],
        ids=["no_es_una_lista", "cantidad_no_numerica", "renglon_incompleto"],
    )
    def test_lo_cargado_llega_roto(self, navegador, productos, cargas):
        """[CP-697]"""
        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=cargas,
            codigo="TOR001",
            cantidad="1",
            metodo_de_pago="Efectivo",
            comentario="Cliente frecuente",
        )

        assert "no se pudo leer la venta en curso. cárguela de nuevo." in texto(respuesta)
        assert cargadas(respuesta) == []
        assert "cliente frecuente" in texto(respuesta)

    @pytest.mark.parametrize(
        "caso",
        ["sin_productos", "sin_metodo", "metodo_inexistente", "comentario_largo", "sin_stock"],
    )
    def test_confirmar_una_venta_incompleta(self, navegador, ana, productos, caso):
        """[CP-698]"""
        cargada = (
            cargar(navegador) if caso == "sin_productos" else cargar(navegador, ("TOR001", "2"))
        )
        metodo = {"sin_metodo": "", "metodo_inexistente": "Debito"}.get(caso, "Efectivo")
        comentario = "x" * 201 if caso == "comentario_largo" else ""
        if caso == "sin_stock":
            vender(ana, [("TOR001", Decimal("39"))], momento(27, 10, 0))

        respuesta = confirmar(navegador, cargada, metodo, comentario)
        visible = texto(respuesta)

        campo, esperado = {
            "sin_productos": ("cargas", "cargue al menos un producto."),
            "sin_metodo": ("metodo_de_pago", "seleccione un método de pago."),
            "metodo_inexistente": ("metodo_de_pago", "seleccione un método de pago."),
            "comentario_largo": ("comentario", "el comentario admite hasta 200 caracteres."),
            "sin_stock": ("cargas", "hay 1"),
        }[caso]
        assert en_el_campo(respuesta, "form_confirmar_venta", campo, esperado)
        if campo == "cargas":
            # Lo cargado muestra su error arriba de la lista del comprobante.
            assert visible.index(esperado) < visible.index("subtotal")
        assert "comprobante" not in respuesta.context or not respuesta.context["comprobante"]
        assert cargadas(respuesta) == cargadas(cargada)
        assert Venta.objects.count() == (1 if caso == "sin_stock" else 0)

    def test_confirmar_muestra_el_resumen_y_la_casilla(self, navegador, productos):
        """[CP-699]"""
        cargada = cargar(navegador, ("TOR001", "2"))

        respuesta = confirmar(navegador, cargada, comentario="Paga con billete grande")
        contenido, visible = respuesta.content.decode(), texto(respuesta)

        assert "tornillo 6 mm 2 $ 224,00 20 % $ 358,40" in visible
        assert all(
            dato in visible
            for dato in ("$ 448,00", "$ 89,60", "efectivo", "paga con billete grande")
        )
        assert "el cobro fue efectuado" in visible
        casilla = re.search(r'<input[^>]*name="cobro_efectuado"[^>]*>', contenido).group(0)
        assert not re.search(r"\schecked[\s=>]", casilla)
        boton = re.search(r'<button[^>]*id="confirmar-cobro"[^>]*>', contenido).group(0)
        assert re.search(r"\sdisabled[\s=>]", boton)
        assert "volver" in visible
        assert respuesta.context["comprobante"]
        assert set(respuesta.context["form_cobro"].fields) == {"comprobante", "cobro_efectuado"}
        assert not Venta.objects.exists()

    def test_volver_desde_la_confirmacion(self, navegador, productos):
        """[CP-700]"""
        confirmacion = confirmar(
            navegador, cargar(navegador, ("TOR001", "2")), comentario="Paga con billete grande"
        )

        respuesta = pedir(
            navegador,
            "volver_venta",
            cargas=confirmacion.context["cargas"],
            metodo_de_pago="Efectivo",
            comentario="Paga con billete grande",
        )

        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert re.search(r'<option[^>]*value="Efectivo"[^>]*selected', respuesta.content.decode())
        assert "paga con billete grande" in texto(respuesta)
        assert not Venta.objects.exists()

    def test_sin_la_casilla_no_se_registra(self, navegador, productos):
        """[CP-701]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))

        respuesta = cobrar(navegador, confirmacion, casilla=False)

        assert en_el_campo(
            respuesta, "form_cobro", "cobro_efectuado", "confirme que el cobro fue efectuado."
        )
        assert not Venta.objects.exists()
        assert stock("TOR001") == 40

    def test_confirmar_el_cobro_registra_la_venta(self, navegador, ana, productos, anuncios):
        """[CP-702]"""
        confirmacion = confirmar(
            navegador, cargar(navegador, ("TOR001", "2")), comentario="  Paga con billete grande  "
        )

        respuesta = cobrar(navegador, confirmacion)

        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.estado, venta.usuario, venta.metodo_de_pago) == (
            "VTA-00000001",
            "Exitosa",
            ana,
            "Efectivo",
        )
        assert (venta.comentario, venta.precio_total, venta.fecha_hora) == (
            "Paga con billete grande",
            Decimal("358.40"),
            momento(27, 10, 30),
        )
        assert venta.clave_cobro is not None
        assert stock("TOR001") == 38
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert [(a["usuario"], a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            (ana, "Registro de venta", "Total $ 358,40 en efectivo", True)
        ]
        assert "venta vta-00000001 registrada con éxito." in texto(
            navegador.get(reverse("ventas:ventas"))
        )

    def test_si_la_venta_cambio_se_muestra_de_nuevo(self, navegador, productos):
        """[CP-703]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))
        productos.primavera.modificar("Primavera", 25)

        nueva = cobrar(navegador, confirmacion)

        assert not Venta.objects.exists()
        visible = texto(nueva)
        assert "la venta cambió desde que se mostró: revísela y confírmela de nuevo." in visible
        assert "25 %" in visible and "$ 336,00" in visible
        assert nueva.context["comprobante"] != confirmacion.context["comprobante"]

        cobrar(navegador, nueva)

        assert Venta.objects.get().precio_total == Decimal("336.00")

    def test_sin_stock_al_confirmar_el_cobro(self, navegador, ana, productos):
        """[CP-704]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))
        vender(ana, [("TOR001", Decimal("39"))], momento(27, 10, 0))

        respuesta = cobrar(navegador, confirmacion)

        assert en_el_campo(respuesta, "form_confirmar_venta", "cargas", "hay 1")
        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert Venta.objects.count() == 1

    def test_comprobante_alterado(self, navegador, productos):
        """[CP-705] paso 1"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))
        firmado = confirmacion.context["comprobante"]
        alterado = firmado[:-1] + ("A" if firmado[-1] != "A" else "B")

        respuesta = cobrar(navegador, confirmacion, comprobante=alterado)

        assert "no se pudo leer la venta en curso. cárguela de nuevo." in texto(respuesta)
        assert cargadas(respuesta) == []
        assert not Venta.objects.exists()

    def test_comprobante_vencido(self, navegador, productos, reloj):
        """[CP-705] paso 2"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))
        reloj.move_to("2026-10-27 14:31:00")  # 61 minutos después

        respuesta = cobrar(navegador, confirmacion)

        assert "la confirmación venció. confírmela de nuevo." in texto(respuesta)
        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert not Venta.objects.exists()

    def test_comprobante_vencido_conserva_el_comentario(self, navegador, productos, reloj):
        """[CP-705] paso 3"""
        carga = cargar(navegador, ("TOR001", "2"))
        confirmacion = confirmar(navegador, carga, comentario="Paga con billete grande")
        reloj.move_to("2026-10-27 14:31:00")  # 61 minutos después

        respuesta = cobrar(navegador, confirmacion)

        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        comentario = respuesta.context["form_confirmar_venta"]["comentario"].value()
        assert comentario == "Paga con billete grande"
        assert "paga con billete grande" in texto(respuesta)
        assert not Venta.objects.exists()

    def test_el_mismo_cobro_dos_veces(self, navegador, productos, anuncios):
        """[CP-706]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))

        primera = cobrar(navegador, confirmacion)
        segunda = cobrar(navegador, confirmacion)

        assert Venta.objects.count() == 1
        assert stock("TOR001") == 38
        for respuesta in (primera, segunda):
            assert respuesta.headers.get("HX-Refresh") == "true"
        assert [a["operacion"] for a in anuncios] == ["Registro de venta"]
        mensajes = texto(navegador.get(reverse("ventas:ventas")))
        assert "venta vta-00000001 registrada con éxito." in mensajes

    def test_cancelar(self, navegador, productos):
        """[CP-707]"""
        vacia = pedir(navegador, "registrar_venta").content.decode()
        boton_vacia = re.search(r'<button[^>]*id="cancelar-venta"[^>]*>', vacia).group(0)
        assert "hx-" not in boton_vacia and "cerrarModal()" in boton_vacia

        cargada = cargar(navegador, ("TOR001", "2"))
        boton = re.search(r'<button[^>]*id="cancelar-venta"[^>]*>', cargada.content.decode()).group(
            0
        )
        assert reverse("ventas:cancelar_venta") in boton

        pregunta = pedir(navegador, "cancelar_venta", cargas=cargada.context["cargas"])
        assert "¿cancelar la venta? se perderán los productos cargados." in texto(pregunta)
        contenido = pregunta.content.decode()
        assert re.search(r"<button[^>]*cerrarModal\(\)[^>]*>\s*Sí, cancelar", contenido)
        assert reverse("ventas:volver_venta") in contenido

        vuelta = pedir(navegador, "volver_venta", cargas=pregunta.context["cargas"])
        assert cargadas(vuelta) == [("TOR001", Decimal("2"))]
        assert not Venta.objects.exists()

    def test_cargar_y_confirmar_no_modifican_nada(self, navegador, productos, anuncios):
        """[CP-708]"""
        lotes_antes = list(
            DescPorExpiracion.objects.get(producto__cod_producto="LAT001").producto.lotes.values()
        )

        cargada = cargar(navegador, ("TOR001", "2"), ("LAT001", "10"))
        sin_latex = pedir(
            navegador, "quitar_producto", cargas=cargada.context["cargas"], codigo="LAT001"
        )
        confirmacion = confirmar(navegador, sin_latex)
        pedir(
            navegador,
            "volver_venta",
            cargas=confirmacion.context["cargas"],
            metodo_de_pago="Efectivo",
        )
        pedir(navegador, "cancelar_venta", cargas=confirmacion.context["cargas"])

        assert not Venta.objects.exists()
        assert (stock("TOR001"), stock("LAT001")) == (40, 16)
        lotes = DescPorExpiracion.objects.get(
            producto__cod_producto="LAT001"
        ).producto.lotes.values()
        assert list(lotes) == lotes_antes
        assert anuncios == []

    def test_agregar_sin_codigo_o_con_cantidad_invalida(self, navegador, productos):
        """[CP-709]"""
        antes = cargar(navegador, ("TOR001", "2"))

        sin_codigo = pedir(
            navegador, "agregar_producto", cargas=antes.context["cargas"], codigo="", cantidad="1"
        )
        no_numeros = [
            pedir(
                navegador,
                "agregar_producto",
                cargas=antes.context["cargas"],
                codigo="TOR001",
                cantidad=cantidad,
            )
            for cantidad in ("abc", "NaN", "Infinity")
        ]

        assert en_el_campo(
            sin_codigo, "form_agregar_producto", "codigo", "ingrese el código del producto."
        )
        for respuesta in no_numeros:
            assert en_el_campo(
                respuesta, "form_agregar_producto", "cantidad", "la cantidad debe ser un número."
            )
        for respuesta in (sin_codigo, *no_numeros):
            assert cargadas(respuesta) == [("TOR001", Decimal("2"))]

    @pytest.mark.parametrize(
        "operacion, cargas",
        [
            ("quitar_producto", "abc"),
            ("confirmar_venta", "abc"),
            ("volver_venta", "abc"),
            ("cancelar_venta", "abc"),
            ("agregar_producto", "5"),
            ("agregar_producto", json.dumps([["TOR001", "Infinity"]])),
            ("agregar_producto", json.dumps([["TOR001", "NaN"]])),
        ],
        ids=["quitar", "confirmar", "volver", "cancelar", "numero", "infinito", "nan"],
    )
    def test_lo_cargado_roto_en_cada_operacion(self, navegador, productos, operacion, cargas):
        """[CP-697] pasos 2 y 3"""
        respuesta = pedir(
            navegador,
            operacion,
            cargas=cargas,
            codigo="TOR001",
            cantidad="1",
            metodo_de_pago="Efectivo",
        )

        assert "no se pudo leer la venta en curso. cárguela de nuevo." in texto(respuesta)
        assert cargadas(respuesta) == []
        assert not Venta.objects.exists()

    def test_una_falla_inesperada_al_registrar(self, navegador, ana, productos, anuncios):
        """[CP-711]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))

        with patch.object(Venta, "registrar", side_effect=RuntimeError("La base no responde")):
            respuesta = cobrar(navegador, confirmacion)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert not Venta.objects.exists()
        assert stock("TOR001") == 40
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (ana, "Registro de venta", False)
        ]
        assert "no se pudo registrar la venta. intente nuevamente." in texto(
            navegador.get(reverse("ventas:ventas"))
        )

    def test_la_venta_cambio_y_ya_no_se_puede_armar(self, navegador, productos):
        """[CP-712]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))
        productos.primavera.modificar("Primavera", 25)
        armar = Venta.armar
        llamadas = []

        def segundo_armado_sin_stock(*argumentos, **opciones):
            # El primer armado es el del registro, que detecta el cambio; los
            # siguientes encuentran que otro vendió el stock en ese instante.
            llamadas.append(argumentos)
            if len(llamadas) == 1:
                return armar(*argumentos, **opciones)
            raise ValidationError({"TOR001": ["No hay stock suficiente: hay 1."]})

        with patch.object(Venta, "armar", side_effect=segundo_armado_sin_stock):
            respuesta = cobrar(navegador, confirmacion)

        visible = texto(respuesta)
        assert visible.count("no hay stock suficiente: hay 1.") == 1
        assert en_el_campo(
            respuesta, "form_confirmar_venta", "cargas", "no hay stock suficiente: hay 1."
        )
        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert not Venta.objects.exists()

    def test_lo_cargado_deja_de_poder_armarse_al_confirmar(
        self, navegador, productos, anuncios, settings
    ):
        """[CP-772]"""
        settings.PASARELA_SIMULADA = True
        settings.MERCADOPAGO_WEBHOOK_SECRET = "secreto-de-prueba"
        settings.MERCADOPAGO_PLAZO_MINUTOS = 5
        cargada = cargar(navegador, ("TOR001", "2"))
        sin_stock = ValidationError({"TOR001": ["No hay stock suficiente: hay 1."]})
        armar = Venta.armar
        llamadas = []

        def armado_posterior_sin_stock(*argumentos, **opciones):
            # El primer armado es el del control del formulario; los siguientes
            # encuentran que otro vendió el stock en ese instante.
            llamadas.append(argumentos)
            if len(llamadas) == 1:
                return armar(*argumentos, **opciones)
            raise sin_stock

        with patch.object(Venta, "armar", side_effect=armado_posterior_sin_stock):
            efectivo = confirmar(navegador, cargada)
        with patch.object(OrdenPago, "crear", side_effect=sin_stock):
            mercado_pago = confirmar(navegador, cargada, metodo_de_pago="Mercado Pago")

        for respuesta in (efectivo, mercado_pago):
            assert texto(respuesta).count("no hay stock suficiente: hay 1.") == 1
            assert en_el_campo(
                respuesta, "form_confirmar_venta", "cargas", "no hay stock suficiente: hay 1."
            )
            assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert not Venta.objects.exists()
        assert not OrdenPago.objects.exists()
        assert anuncios == []

    def test_un_rechazo_del_registro_que_el_armado_no_repite(self, navegador, productos, anuncios):
        """[CP-773]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2")))
        rechazo = ValidationError({"TOR001": ["Error simulado del registro."]})

        with patch.object(Venta, "registrar", side_effect=rechazo):
            respuesta = cobrar(navegador, confirmacion)

        assert texto(respuesta).count("error simulado del registro.") == 1
        assert en_el_campo(
            respuesta, "form_confirmar_venta", "cargas", "error simulado del registro."
        )
        assert cargadas(respuesta) == [("TOR001", Decimal("2"))]
        assert "tor001 2 $ 224,00 20 % $ 358,40" in texto(respuesta)
        assert not Venta.objects.exists()
        assert stock("TOR001") == 40
        assert anuncios == []

    def test_volver_o_quitar_cuando_lo_cargado_ya_no_se_puede_armar(
        self, navegador, ana, productos
    ):
        """[CP-774]"""
        confirmacion = confirmar(navegador, cargar(navegador, ("TOR001", "2"), ("LAT001", "1")))
        vender(ana, [("TOR001", Decimal("39"))], momento(27, 10, 0))

        vuelta = pedir(
            navegador,
            "volver_venta",
            cargas=confirmacion.context["cargas"],
            metodo_de_pago="Efectivo",
        )
        sin_latex = pedir(
            navegador, "quitar_producto", cargas=vuelta.context["cargas"], codigo="LAT001"
        )

        assert cargadas(vuelta) == [("TOR001", Decimal("2")), ("LAT001", Decimal("1"))]
        assert cargadas(sin_latex) == [("TOR001", Decimal("2"))]
        for respuesta in (vuelta, sin_latex):
            assert en_el_campo(
                respuesta, "form_confirmar_venta", "cargas", "no hay stock suficiente: hay 1."
            )
        assert Venta.objects.count() == 1


# ############################################################################
# LOS NÚMEROS FUERA DE RANGO — D-703
# ############################################################################

GIGANTE = "9" * 31


@pytest.mark.django_db
class TestNumerosFueraDeRangoVenta:
    def test_agregar_con_numeros_fuera_de_rango(self, navegador, productos):
        """[CP-1311]"""
        Producto.objects.filter(cod_producto="TOR001").update(
            precio_venta=Decimal("2240.00"), cant_stock=Decimal("50000000")
        )
        inicio = pedir(navegador, "registrar_venta")

        for cantidad in ("1000000", GIGANTE):
            respuesta = pedir(
                navegador,
                "agregar_producto",
                cargas=inicio.context["cargas"],
                codigo="TOR001",
                cantidad=cantidad,
            )
            assert en_el_campo(
                respuesta,
                "form_agregar_producto",
                "cantidad",
                "la cantidad no puede superar 999.999,99.",
            ), cantidad
            assert cargadas(respuesta) == []

        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=inicio.context["cargas"],
            codigo="TOR001",
            cantidad="50000",
        )
        assert en_el_campo(
            respuesta,
            "form_agregar_producto",
            "codigo",
            "el total de la venta supera el máximo permitido.",
        )
        assert cargadas(respuesta) == []

    @pytest.mark.parametrize("cantidad", ["1000000", GIGANTE], ids=["un_millon", "gigante"])
    def test_lo_cargado_alterado_fuera_de_rango(self, navegador, productos, cantidad):
        """[CP-697] paso 4"""
        respuesta = pedir(
            navegador,
            "agregar_producto",
            cargas=json.dumps([["TOR001", cantidad]]),
            codigo="TOR001",
            cantidad="2",
        )

        assert "no se pudo leer la venta en curso. cárguela de nuevo." in texto(respuesta)
        assert cargadas(respuesta) == []


# ############################################################################
# 20. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-76, D-951
# ############################################################################


class TestRecorridoCompletoDelRegistro:
    def test_recorrido_completo_del_registro_de_una_venta(
        self, navegador, ana, productos, anuncios
    ):
        """[CP-1703]"""
        # 1. El botón de la pantalla abre la ventana vacía.
        assert (
            reverse("ventas:registrar_venta")
            in navegador.get(reverse("ventas:ventas")).content.decode()
        )
        assert cargadas(pedir(navegador, "registrar_venta")) == []

        # 2. Agregar los productos: cada uno con el descuento que le corresponde.
        cargada = cargar(navegador, ("TOR001", "2"), ("LAT001", "8"))
        visible = texto(cargada)
        assert "tor001 2 $ 224,00 20 % $ 358,40" in visible
        assert "lat001 6 $ 224,00 30 % $ 940,80" in visible
        assert all(importe in visible for importe in ("$ 2.240,00", "$ 492,80", "$ 1.747,20"))

        # 3. Confirmar en efectivo: el comprobante y la casilla del cobro, sin registrar.
        confirmacion = confirmar(navegador, cargada)
        assert "el cobro fue efectuado" in texto(confirmacion)
        assert "$ 1.747,20" in texto(confirmacion)
        assert not Venta.objects.exists()

        # 4. Confirmar el cobro: la venta, el stock, los lotes, la ganancia y el anuncio.
        respuesta = cobrar(navegador, confirmacion)
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = Venta.objects.get()
        assert (venta.cod_venta, venta.estado, venta.metodo_de_pago, venta.usuario) == (
            "VTA-00000001",
            "Exitosa",
            "Efectivo",
            ana,
        )
        assert (venta.subtotal, venta.descuento_total, venta.precio_total) == (
            Decimal("2240.00"),
            Decimal("492.80"),
            Decimal("1747.20"),
        )
        assert venta.fecha_hora == momento(27, 10, 30)
        assert sorted(
            (item.cod_producto, item.cantidad, item.porcentaje_desc) for item in venta.items.all()
        ) == [("LAT001", 2, 0), ("LAT001", 6, 30), ("TOR001", 2, 20)]
        assert (stock("TOR001"), stock("LAT001")) == (38, 8)
        latex = Producto.objects.get(cod_producto="LAT001")
        assert {
            lote.fecha_expiracion: lote.cant_unidades
            for lote in latex.lotes.all()
            if lote.cant_unidades
        } == {date(2026, 12, 6): Decimal("8")}
        assert venta.ganancia == Decimal("747.20")  # 1747,20 − 10 × 100,00
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (ana, "Registro de venta", True)
        ]
        assert "vta-00000001 registrada con éxito" in texto(navegador.get(reverse("ventas:ventas")))
