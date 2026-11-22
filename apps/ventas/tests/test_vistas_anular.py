"""
Pruebas de la anulación de una venta desde la pantalla — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla de ventas y las
ventanas de la anulación con el cliente de pruebas de Django, como lo haría el
navegador, y verifica lo que se muestra y lo que queda registrado.

Fuentes: CU-77, RF-13, CO-87, CO-88, el DSS de CU-77, los DSD de CO-87 y CO-88
y las decisiones del autor D-304, D-305, D-346 a D-348, D-355, D-383 a D-389,
D-396 y D-397.

La anulación tiene una dirección por paso (D-396), con la clave de la venta:
  anular_venta          GET   el botón de la lista: la ventana de la anulación
  confirmar_anulacion   POST  "Aceptar": la confirmación
  volver_anulacion      POST  "Volver" de la confirmación: la ventana otra vez
  aplicar_anulacion     POST  "Sí, anular": la anulación
Los campos son razon_anulacion y notas_anulacion.

Que un error aparezca debajo de su dato se verifica por su lugar en la ventana:
el de la razón, entre la lista de las razones y las notas; el de las notas,
después de las notas.

La hora se congela en el miércoles 28/10/2026 a las 10:00 (hora local). La
reposición automática se simula (D-43).
"""

import html
import re
from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.inventario.models import Producto
from apps.ventas.models import HistorialDescuento, Venta

from .conftest import sin_permiso, vender

AHORA = "2026-10-28 13:00:00"  # 10:00 en la hora local (UTC-3)
NO_EXISTE = 999999

VENTANA = "anular_venta"
CONFIRMAR = "confirmar_anulacion"
VOLVER = "volver_anulacion"
APLICAR = "aplicar_anulacion"
ENVIOS = [CONFIRMAR, VOLVER, APLICAR]

ROBO = "el valor 'robo' no es una opción válida."
DEVOLVIO = "El cliente devolvió los tornillos"


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    assert respuesta.status_code == 200
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode().lower())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def direccion(nombre, clave):
    return reverse(f"ventas:{nombre}", args=[clave])


def abrir(navegador, clave):
    """El botón de anular: pide la ventana de la anulación."""
    return navegador.get(direccion(VENTANA, clave), HTTP_HX_REQUEST="true")


def enviar(navegador, nombre, clave, razon, notas=""):
    """Envía la razón y las notas a una de las tres direcciones que reciben datos."""
    datos = {"razon_anulacion": razon, "notas_anulacion": notas}
    return navegador.post(direccion(nombre, clave), datos, HTTP_HX_REQUEST="true")


def aceptar(navegador, clave, razon, notas=""):
    return enviar(navegador, CONFIRMAR, clave, razon, notas)


def volver(navegador, clave, razon, notas=""):
    return enviar(navegador, VOLVER, clave, razon, notas)


def aplicar(navegador, clave, razon, notas=""):
    return enviar(navegador, APLICAR, clave, razon, notas)


def la_lista(navegador):
    return texto(navegador.get(reverse("ventas:ventas")))


def leer(venta):
    return Venta.objects.get(pk=venta.pk)


def stock(codigo):
    return Producto.objects.get(cod_producto=codigo).cant_stock


def es_la_ventana_de_anulacion(respuesta):
    return re.search(r'<select[^>]*name="razon_anulacion"', respuesta.content.decode()) is not None


def es_la_confirmacion(respuesta):
    return "esta acción no se puede deshacer" in texto(respuesta)


def debajo_de(respuesta, campo, error):
    """
    Si el error aparece debajo del dato: el de la razón, entre la lista y las
    notas; el de las notas, después de las notas.
    """
    contenido = html.unescape(respuesta.content.decode()).lower()
    lugar = contenido.find(error)
    fin_razon = contenido.find("</select>", contenido.find('name="razon_anulacion"'))
    inicio_notas = contenido.find("<textarea")
    fin_notas = contenido.find("</textarea>", inicio_notas)
    if campo == "razon_anulacion":
        return fin_razon < lugar < inicio_notas
    return fin_notas < lugar


def notas_escritas(respuesta):
    return re.search(
        r'<textarea[^>]*name="notas_anulacion"[^>]*>(.*?)</textarea>',
        respuesta.content.decode(),
        re.S,
    ).group(1)


def columnas_del_detalle(contenido):
    """Las columnas de la tabla y las que ocupa el detalle desplegado de cada venta."""
    encabezado = re.search(r"<thead>(.*?)</thead>", contenido, re.S).group(1)
    detalles = re.findall(r'<tr class="fila-detalle"[^>]*>\s*<td colspan="(\d+)"', contenido)
    return len(re.findall(r"<th[\s>]", encabezado)), [int(ocupa) for ocupa in detalles]


def resumen(anuncios):
    return [(a["usuario"], a["operacion"], a["detalle"], a["exito"]) for a in anuncios]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reloj():
    with freeze_time(AHORA):
        yield


@pytest.fixture
def ventas(ventas_de_pantalla):
    """
    Las ventas de la precondición común de las pantallas (VTA-00000001 a
    VTA-00000003) y dos de Bruno Díaz, de 1 unidad de TOR001 (179,20):
      VTA-00000004  22/09/2026 10:00  su plazo terminó el 27/10/2026
      VTA-00000005  23/09/2026 10:00  su plazo termina hoy, 28/10/2026
    """
    bruno = ventas_de_pantalla.bruno
    cuarta = vender(
        bruno, [("TOR001", Decimal("1"))], timezone.make_aware(datetime(2026, 9, 22, 10, 0))
    )
    quinta = vender(
        bruno, [("TOR001", Decimal("1"))], timezone.make_aware(datetime(2026, 9, 23, 10, 0))
    )
    return SimpleNamespace(**vars(ventas_de_pantalla), cuarta=cuarta, quinta=quinta)


# ############################################################################
# 9. ANULAR UNA VENTA — CU-77, D-383 a D-389, D-396, D-397
# ############################################################################


class TestElBotonDeAnular:
    def test_en_cada_venta_y_segun_el_permiso(self, navegador, ana, ventas):
        """[CP-761]"""
        todas = (ventas.primera, ventas.segunda, ventas.tercera, ventas.cuarta, ventas.quinta)

        contenido = navegador.get(reverse("ventas:ventas")).content.decode()

        assert re.search(r"<th[^>]*>\s*Acciones\s*</th>", contenido)
        for venta in todas:
            boton = re.search(
                rf'<button[^>]*aria-label="Anular la venta {venta.cod_venta}"[^>]*>', contenido
            )
            assert boton, venta.cod_venta
            assert re.search(r'class="[^"]*\beliminar\b', boton.group())
            assert f'hx-get="{direccion(VENTANA, venta.pk)}"' in boton.group()
        assert columnas_del_detalle(contenido) == (7, [7] * 5)

        with sin_permiso(ana, "ventas.anular_venta"):
            contenido = navegador.get(reverse("ventas:ventas")).content.decode()

        assert not re.search(r"<th[^>]*>\s*Acciones\s*</th>", contenido)
        assert "Anular la venta" not in contenido
        assert all(venta.cod_venta in contenido for venta in todas)
        assert columnas_del_detalle(contenido) == (6, [6] * 5)


class TestLaVentanaDeAnulacion:
    def test_datos_productos_y_anulacion(self, navegador, ventas, anuncios):
        """[CP-762]"""
        respuesta = abrir(navegador, ventas.primera.pk)
        contenido, visible = respuesta.content.decode(), texto(respuesta)

        assert all(
            dato in visible
            for dato in (
                "datos de la venta",
                "vta-00000001",
                "27/10/2026 10:30",
                "ana lópez",
                "efectivo",
                "exitosa",
                "$ 158,40",
                "$ 0,00",
                "paga con billete grande",
                "lista de productos",
                "tornillo 6 mm tor001 2 $ 224,00 20 % $ 358,40",
                "subtotal $ 448,00",
                "descuentos − $ 89,60",
                "precio total $ 358,40",
                "anular venta",
                "razón de anulación",
                "notas de la anulación",
                "aceptar",
                "cancelar",
            )
        )

        # La razón: "Seleccionar…" (sin valor) y las tres razones, ninguna elegida.
        lista = re.search(
            r'<select[^>]*name="razon_anulacion"[^>]*>(.*?)</select>', contenido, re.S
        ).group(1)
        opciones = re.findall(
            r'<option([^>]*)value="([^"]*)"([^>]*)>\s*([^<]*?)\s*</option>', lista
        )
        assert [(valor, nombre) for _, valor, _, nombre in opciones] == [
            ("", "Seleccionar…"),
            ("Devolución", "Devolución"),
            ("Mercadería defectuosa", "Mercadería defectuosa"),
            ("Otro", "Otro"),
        ]
        assert not any("selected" in antes + despues for antes, valor, despues, _ in opciones[1:])

        # Las notas: vacías, con la indicación "Texto" y hasta 200 caracteres.
        notas = re.search(
            r'<textarea([^>]*name="notas_anulacion"[^>]*)>(.*?)</textarea>', contenido, re.S
        )
        assert 'placeholder="Texto"' in notas.group(1)
        assert 'maxlength="200"' in notas.group(1)
        assert notas.group(2).strip() == ""

        # "Aceptar" envía la razón y las notas a la confirmación de esta venta;
        # "Cancelar" y la cruz solo cierran.
        assert f'hx-post="{direccion(CONFIRMAR, ventas.primera.pk)}"' in contenido
        for cerrar in (
            re.search(r"<button[^>]*>\s*Cancelar\s*</button>", contenido).group(),
            re.search(r'<button[^>]*aria-label="Cerrar"[^>]*>', contenido).group(),
        ):
            assert "cerrarModal()" in cerrar
            assert "hx-" not in cerrar

        segunda = abrir(navegador, ventas.quinta.pk)
        assert "vta-00000005" in texto(segunda)
        assert es_la_ventana_de_anulacion(segunda)

        assert leer(ventas.primera).estado == "Exitosa"
        assert leer(ventas.quinta).estado == "Exitosa"
        assert anuncios == []

    @pytest.mark.parametrize(
        "caso, aviso",
        [
            ("anulada", "la venta ya está anulada."),
            ("vencida", "el plazo de anulación se encuentra vencido."),
            ("no_existe", "la venta no existe."),
            ("vencida_y_anulada", "la venta ya está anulada."),
        ],
    )
    def test_una_venta_que_no_se_puede_anular(self, navegador, ventas, anuncios, caso, aviso):
        """[CP-763]"""
        clave = {
            "anulada": ventas.tercera.pk,
            "vencida": ventas.cuarta.pk,
            "no_existe": NO_EXISTE,
            "vencida_y_anulada": ventas.cuarta.pk,
        }[caso]
        if caso == "vencida_y_anulada":
            ventas.cuarta.anular("Otro", "", fecha=date(2026, 10, 20))
        antes = list(Venta.objects.order_by("pk").values())

        respuesta = abrir(navegador, clave)

        assert aviso in texto(respuesta)
        assert not es_la_ventana_de_anulacion(respuesta)
        assert list(Venta.objects.order_by("pk").values()) == antes
        assert anuncios == []


class TestAnular:
    def test_por_devolucion(self, navegador, ana, ventas, anuncios):
        """[CP-764]"""
        items = list(ventas.primera.items.values())
        historial = list(HistorialDescuento.objects.values())

        notas = "El cliente devolvió los tornillos"
        assert es_la_confirmacion(aceptar(navegador, ventas.primera.pk, "Devolución", notas))
        assert leer(ventas.primera).estado == "Exitosa"

        respuesta = aplicar(navegador, ventas.primera.pk, "Devolución", notas)

        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = leer(ventas.primera)
        assert (venta.estado, venta.razon_anulacion, venta.notas_anulacion) == (
            "Anulada",
            "Devolución",
            "El cliente devolvió los tornillos",
        )
        # La ganancia y la pérdida quedan como estaban; la anulación, aparte (D-1053).
        assert (venta.ganancia, venta.perdida, venta.perdida_anulacion) == (
            Decimal("158.40"),
            0,
            0,
        )
        assert venta.fecha_hora_anulacion is not None
        assert list(venta.items.values()) == items
        assert list(HistorialDescuento.objects.values()) == historial
        assert stock("TOR001") == 35
        assert resumen(anuncios) == [(ana, "Anulación de venta", "VTA-00000001", True)]

        lista = la_lista(navegador)
        assert "venta vta-00000001 anulada con éxito." in lista
        assert "el cliente devolvió los tornillos" in lista

    def test_por_otras_razones(self, navegador, ana, ventas, anuncios):
        """[CP-765]"""
        aplicar(navegador, ventas.segunda.pk, "Mercadería defectuosa", "")

        venta = leer(ventas.segunda)
        assert (venta.estado, venta.razon_anulacion, venta.notas_anulacion) == (
            "Anulada",
            "Mercadería defectuosa",
            None,
        )
        assert (venta.ganancia, venta.perdida, venta.perdida_anulacion) == (
            Decimal("124.00"),
            0,
            Decimal("100.00"),
        )
        assert "venta vta-00000002 anulada con éxito." in la_lista(navegador)

        aplicar(navegador, ventas.quinta.pk, "Otro", "x" * 200)

        venta = leer(ventas.quinta)
        assert (venta.estado, venta.razon_anulacion, venta.notas_anulacion) == (
            "Anulada",
            "Otro",
            "x" * 200,
        )
        assert (venta.ganancia, venta.perdida, venta.perdida_anulacion) == (
            Decimal("79.20"),
            0,
            Decimal("100.00"),
        )
        assert "venta vta-00000005 anulada con éxito." in la_lista(navegador)

        aplicar(navegador, ventas.primera.pk, "Otro", "   ")

        venta = leer(ventas.primera)
        assert (venta.estado, venta.razon_anulacion, venta.notas_anulacion) == (
            "Anulada",
            "Otro",
            None,
        )
        assert (venta.ganancia, venta.perdida, venta.perdida_anulacion) == (
            Decimal("158.40"),
            0,
            Decimal("200.00"),
        )

        assert resumen(anuncios) == [
            (ana, "Anulación de venta", "VTA-00000002", True),
            (ana, "Anulación de venta", "VTA-00000005", True),
            (ana, "Anulación de venta", "VTA-00000001", True),
        ]
        assert (stock("TOR001"), stock("CEM001F")) == (35, Decimal("47.5"))

    @pytest.mark.parametrize(
        "razon, notas, envio, campo, error",
        [
            ("", "Sin razón", CONFIRMAR, "razon_anulacion", "seleccione la razón de la anulación."),
            ("Robo", "", CONFIRMAR, "razon_anulacion", ROBO),
            (
                "Otro",
                "x" * 201,
                CONFIRMAR,
                "notas_anulacion",
                "asegúrese de que este valor tenga como máximo 200 caracteres (tiene 201).",
            ),
            ("Robo", "", APLICAR, "razon_anulacion", ROBO),
        ],
        ids=["sin_razon", "razon_invalida", "notas_largas", "confirmar_alterado"],
    )
    def test_con_datos_invalidos(
        self, navegador, ventas, anuncios, razon, notas, envio, campo, error
    ):
        """[CP-766]"""
        respuesta = enviar(navegador, envio, ventas.primera.pk, razon, notas)
        contenido = respuesta.content.decode()

        assert error in texto(respuesta)
        assert debajo_de(respuesta, campo, error)
        assert es_la_ventana_de_anulacion(respuesta)
        assert not es_la_confirmacion(respuesta)
        assert "vta-00000001" in texto(respuesta)
        assert notas_escritas(respuesta).strip() == notas
        if razon == "Otro":
            assert re.search(r'<option[^>]*value="Otro"[^>]*selected', contenido)
        venta = leer(ventas.primera)
        assert (venta.estado, venta.razon_anulacion, venta.ganancia) == (
            "Exitosa",
            None,
            Decimal("158.40"),
        )
        assert anuncios == []

    def test_anulada_por_otro_mientras_estaba_abierta(self, navegador, ventas, anuncios):
        """[CP-767] paso 1"""
        assert es_la_ventana_de_anulacion(abrir(navegador, ventas.primera.pk))
        leer(ventas.primera).anular("Devolución", "")

        respuesta = aceptar(navegador, ventas.primera.pk, "Otro", "Segunda")

        assert "la venta ya está anulada." in texto(respuesta)
        assert not es_la_ventana_de_anulacion(respuesta)
        assert not es_la_confirmacion(respuesta)
        venta = leer(ventas.primera)
        assert (venta.razon_anulacion, venta.notas_anulacion) == ("Devolución", None)
        assert anuncios == []

    @pytest.mark.parametrize("envio", ENVIOS)
    @pytest.mark.parametrize(
        "caso, aviso",
        [
            ("anulada", "la venta ya está anulada."),
            ("vencida", "el plazo de anulación se encuentra vencido."),
            ("no_existe", "la venta no existe."),
        ],
    )
    def test_una_venta_que_ya_no_se_puede_anular(
        self, navegador, ventas, anuncios, caso, aviso, envio
    ):
        """[CP-767] pasos 2 a 4"""
        clave = {
            "anulada": ventas.tercera.pk,
            "vencida": ventas.cuarta.pk,
            "no_existe": NO_EXISTE,
        }[caso]
        antes = list(Venta.objects.order_by("pk").values())

        respuesta = enviar(navegador, envio, clave, "Otro")

        assert aviso in texto(respuesta)
        assert not es_la_ventana_de_anulacion(respuesta)
        assert not es_la_confirmacion(respuesta)
        assert list(Venta.objects.order_by("pk").values()) == antes
        assert anuncios == []

    def test_anulada_por_otro_durante_la_confirmacion(self, navegador, ventas, anuncios):
        """[CP-767] paso 5"""
        assert es_la_confirmacion(aceptar(navegador, ventas.quinta.pk, "Otro"))
        leer(ventas.quinta).anular("Devolución", "")

        respuesta = aplicar(navegador, ventas.quinta.pk, "Otro")

        assert "la venta ya está anulada." in texto(respuesta)
        assert not es_la_ventana_de_anulacion(respuesta)
        assert not es_la_confirmacion(respuesta)
        assert leer(ventas.quinta).razon_anulacion == "Devolución"
        assert anuncios == []

    def test_anulada_entre_el_control_y_la_anulacion(self, navegador, ventas, anuncios):
        """[CP-776]"""
        anular_original = Venta.anular

        def otro_usuario_anula_antes(venta, *argumentos, **opciones):
            # La pantalla ya controló que se podía anular: otro usuario la anula
            # justo antes de que esta anulación la bloquee.
            anular_original(leer(venta), "Devolución", "")
            return anular_original(venta, *argumentos, **opciones)

        with patch.object(Venta, "anular", otro_usuario_anula_antes):
            respuesta = aplicar(navegador, ventas.primera.pk, "Otro", "Segunda")

        assert "la venta ya está anulada." in texto(respuesta)
        assert "HX-Refresh" not in respuesta.headers
        assert not es_la_ventana_de_anulacion(respuesta)
        assert not es_la_confirmacion(respuesta)
        venta = leer(ventas.primera)
        assert (venta.estado, venta.razon_anulacion, venta.notas_anulacion) == (
            "Anulada",
            "Devolución",
            None,
        )
        assert anuncios == []


class TestLaConfirmacion:
    @pytest.mark.parametrize(
        "razon, notas, reenviadas",
        [
            ("Devolución", DEVOLVIO, DEVOLVIO),
            ("Otro", "", ""),
            ("Otro", f"  {DEVOLVIO}  ", DEVOLVIO),
        ],
        ids=["con_notas", "sin_notas", "notas_con_espacios"],
    )
    def test_aceptar_pide_la_confirmacion(
        self, navegador, ventas, anuncios, razon, notas, reenviadas
    ):
        """[CP-770]"""
        respuesta = aceptar(navegador, ventas.primera.pk, razon, notas)
        contenido = respuesta.content.decode()

        assert (
            "¿está seguro de que quiere anular la venta vta-00000001? "
            "esta acción no se puede deshacer." in texto(respuesta)
        )
        assert "modal-icono-alerta" in contenido
        assert not es_la_ventana_de_anulacion(respuesta)

        # Un formulario que envía a la anulación de esta venta la razón y las
        # notas validadas, ocultas; "Sí, anular" lo envía y "Volver" las envía
        # para volver a la ventana de esta venta.
        formulario = re.search(
            rf'<form[^>]*hx-post="{direccion(APLICAR, ventas.primera.pk)}"[^>]*>(.*?)</form>',
            contenido,
            re.S,
        ).group(1)
        ocultos = dict(
            re.findall(
                r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', formulario
            )
        )
        # El token CSRF también va oculto, como en todos los formularios.
        ocultos.pop("csrfmiddlewaretoken")
        assert {nombre: html.unescape(valor) for nombre, valor in ocultos.items()} == {
            "razon_anulacion": razon,
            "notas_anulacion": reenviadas,
        }
        si_anular = re.search(r"<button([^>]*)>\s*Sí, anular\s*</button>", formulario).group(1)
        assert 'type="submit"' in si_anular
        destino = re.search(r'hx-post="([^"]*)"', si_anular)
        assert destino is None or destino.group(1) == direccion(APLICAR, ventas.primera.pk)
        boton_volver = re.search(r"<button([^>]*)>\s*Volver\s*</button>", formulario).group(1)
        assert f'hx-post="{direccion(VOLVER, ventas.primera.pk)}"' in boton_volver

        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []

    def test_volver_con_lo_cargado(self, navegador, ventas, anuncios):
        """[CP-771] paso 1"""
        notas = "El cliente devolvió los tornillos"
        assert es_la_confirmacion(aceptar(navegador, ventas.primera.pk, "Devolución", notas))

        respuesta = volver(navegador, ventas.primera.pk, "Devolución", notas)
        contenido = respuesta.content.decode()

        assert es_la_ventana_de_anulacion(respuesta)
        assert "vta-00000001" in texto(respuesta)
        assert re.search(r'<option[^>]*value="Devolución"[^>]*selected', contenido)
        assert notas_escritas(respuesta).strip() == notas
        assert 'role="alert"' not in contenido
        assert "seleccione la razón" not in texto(respuesta)
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []

    def test_volver_cuando_ya_no_se_puede_anular(self, navegador, ventas, anuncios):
        """[CP-771] paso 2"""
        assert es_la_confirmacion(aceptar(navegador, ventas.quinta.pk, "Otro"))
        leer(ventas.quinta).anular("Devolución", "")

        respuesta = volver(navegador, ventas.quinta.pk, "Otro")

        assert "la venta ya está anulada." in texto(respuesta)
        assert not es_la_ventana_de_anulacion(respuesta)
        assert leer(ventas.quinta).razon_anulacion == "Devolución"
        assert anuncios == []

    def test_volver_con_datos_alterados(self, navegador, ventas, anuncios):
        """[CP-771] paso 3"""
        respuesta = volver(navegador, ventas.primera.pk, "Robo")

        assert es_la_ventana_de_anulacion(respuesta)
        assert "vta-00000001" in texto(respuesta)
        assert ROBO in texto(respuesta)
        assert debajo_de(respuesta, "razon_anulacion", ROBO)
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []

    def test_volver_con_las_notas_validadas(self, navegador, ventas, anuncios):
        """[CP-771] paso 4"""
        respuesta = volver(navegador, ventas.primera.pk, "Otro", f"  {DEVOLVIO}  ")
        contenido = respuesta.content.decode()

        assert es_la_ventana_de_anulacion(respuesta)
        assert re.search(r'<option[^>]*value="Otro"[^>]*selected', contenido)
        assert notas_escritas(respuesta) == DEVOLVIO
        assert 'role="alert"' not in contenido
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []


class TestAccesoALaAnulacion:
    def test_sin_sesion(self, ventas, anuncios):
        """[CP-768] paso 1"""
        anonimo = Client()
        respuestas = [anonimo.get(direccion(VENTANA, ventas.primera.pk))]
        respuestas += [
            anonimo.post(direccion(envio, ventas.primera.pk), {"razon_anulacion": "Otro"})
            for envio in ENVIOS
        ]

        for respuesta in respuestas:
            assert respuesta.status_code == 302
            assert reverse("usuarios:login") in respuesta.url
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []

    def test_sin_el_permiso_de_anular(self, navegador, ana, ventas, anuncios):
        """[CP-768] paso 2"""
        with sin_permiso(ana, "ventas.anular_venta"):
            respuestas = [abrir(navegador, ventas.primera.pk)]
            respuestas += [enviar(navegador, envio, ventas.primera.pk, "Otro") for envio in ENVIOS]

        for respuesta in respuestas:
            assert "no tiene acceso para anular ventas." in texto(respuesta)
            assert not es_la_ventana_de_anulacion(respuesta)
            assert not es_la_confirmacion(respuesta)
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []

    def test_otro_metodo(self, navegador, ventas, anuncios):
        """[CP-768] paso 3"""
        datos = {"razon_anulacion": "Otro"}
        ventana = direccion(VENTANA, ventas.primera.pk)
        respuestas = [navegador.post(ventana, datos), navegador.put(ventana)]
        respuestas += [navegador.get(direccion(envio, ventas.primera.pk)) for envio in ENVIOS]

        assert [respuesta.status_code for respuesta in respuestas] == [405] * 5
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []

    def test_sin_el_token(self, ana, ventas, anuncios):
        """[CP-768] paso 4"""
        con_control = Client(enforce_csrf_checks=True)
        con_control.force_login(ana)

        respuestas = [
            con_control.post(direccion(envio, ventas.primera.pk), {"razon_anulacion": "Otro"})
            for envio in ENVIOS
        ]

        assert [respuesta.status_code for respuesta in respuestas] == [403] * 3
        assert leer(ventas.primera).estado == "Exitosa"
        assert anuncios == []


class TestFallaAlAnular:
    def test_una_falla_inesperada(self, navegador, ana, ventas, anuncios):
        """[CP-769]"""
        with patch.object(Venta, "save", side_effect=RuntimeError("La base no responde")):
            respuesta = aplicar(navegador, ventas.primera.pk, "Otro")

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert "no se pudo anular la venta. intente nuevamente." in la_lista(navegador)
        assert leer(ventas.primera).estado == "Exitosa"
        assert resumen(anuncios) == [(ana, "Anulación de venta", "VTA-00000001", False)]


# ############################################################################
# 20. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-77, D-951
# ############################################################################


class TestRecorridoCompletoDeLaAnulacion:
    def test_recorrido_completo_de_la_anulacion_de_una_venta(
        self, navegador, ana, ventas, anuncios
    ):
        """[CP-1704]"""
        primera = ventas.primera
        items = list(primera.items.values())

        # 1. El botón de la lista abre la ventana con el detalle y la razón.
        assert (
            direccion(VENTANA, primera.pk)
            in navegador.get(reverse("ventas:ventas")).content.decode()
        )
        ventana = abrir(navegador, primera.pk)
        assert es_la_ventana_de_anulacion(ventana)
        visible = texto(ventana)
        assert "vta-00000001" in visible and "tor001" in visible
        for razon in ("devolución", "mercadería defectuosa", "otro"):
            assert razon in visible, razon

        # 2. La razón y la nota: se pide la confirmación, la venta sigue igual.
        notas = "Tornillos oxidados"
        assert es_la_confirmacion(aceptar(navegador, primera.pk, "Mercadería defectuosa", notas))
        assert leer(primera).estado == "Exitosa"

        # 3. Confirmar: la venta anulada, la ganancia, la pérdida y el anuncio.
        respuesta = aplicar(navegador, primera.pk, "Mercadería defectuosa", notas)
        assert respuesta.headers.get("HX-Refresh") == "true"
        venta = leer(primera)
        assert (venta.estado, venta.razon_anulacion, venta.notas_anulacion) == (
            "Anulada",
            "Mercadería defectuosa",
            "Tornillos oxidados",
        )
        assert (venta.ganancia, venta.perdida, venta.perdida_anulacion) == (
            Decimal("158.40"),
            0,
            Decimal("200.00"),
        )
        assert list(venta.items.values()) == items
        assert stock("TOR001") == 35
        assert resumen(anuncios) == [(ana, "Anulación de venta", "VTA-00000001", True)]
        assert "venta vta-00000001 anulada con éxito." in la_lista(navegador)
