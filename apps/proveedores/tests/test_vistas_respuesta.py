"""
Pruebas de la página de la respuesta del proveedor, la que abre el enlace del
correo de la consulta de disponibilidad (CU-33) — Gestión Gama.

Pruebas de integración: cada una usa la página con el cliente de pruebas de
Django, sin iniciar sesión, como lo haría el navegador del proveedor, y
verifica lo que recibe, lo que queda en la base y lo que se anuncia. Dos
recorridos completos: el de la función, de la consulta manual a la respuesta
guardada, y el de CU-33.

Fuentes: CU-33, CO-128 a CO-130, el DSS de CU-33, RF-07, RNF-10 y las
decisiones del autor D-954 a D-962 (respuestas 407 a 429).

Lo que envía la página (D-962, respuesta 429): por cada producto,
disponible_<código> ("si" o "no"; sin marcar no se envía) y precio_<código>
(el precio unitario, con punto decimal, como lo envía el navegador). Los
errores se buscan como texto en la fila de su producto o arriba de la tabla,
sin depender de los nombres internos de la página.

Fronteras simuladas:
  - la fecha y la hora se fijan;
  - lo que cambia entre dos pasos se cambia en la base entre los dos pedidos;
  - base de datos: para simular una falla inesperada, el guardado de la
    respuesta lanza DatabaseError;
  - el script de la página no se ejecuta: se verifica lo que necesita.
"""

import html
import re
from decimal import Decimal
from html.parser import HTMLParser
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import Consulta, RespuestaProveedor

from .conftest import en_hora
from .test_models import (
    CODIGO_INEXISTENTE,
    CODIGO_LOPEZ,
    CODIGO_PEREZ,
    NO_VALIDO,
    PENDIENTE_UNO,
    REFERENCIA,
    USADO,
    VENCIDO,
    como_quedo,
    consulta_grande,  # noqa: F401 (fixture)
    consulta_uno,  # noqa: F401 (fixture)
    martillo_y_clavos,  # noqa: F401 (fixture)
    respuesta_de,
)
from .test_vistas_consulta_manual import (
    DIRECCION,
    ENLACE,
    URL_CONFIRMAR as URL_CONFIRMAR_CONSULTA,
    URL_CONSULTAS,
    URL_NUEVA,
    URL_PRODUCTOS,
    aplicar as aplicar_consulta,
    datos as datos_consulta,
    gerente,  # noqa: F401 (fixture)
    pedido,
    usuario_gerente,  # noqa: F401 (fixture)
)

URL_RESPONDER = "proveedores:responder_consulta"
URL_CONFIRMAR = "proveedores:confirmar_respuesta"
URL_APLICAR = "proveedores:aplicar_respuesta"
URL_CANCELAR = "proveedores:cancelar_respuesta"

SIN_DISPONIBILIDAD = "Indicá si tenés disponible el producto."
CONFIRMA = "¿Estás seguro de que querés enviar la respuesta? Después no se puede modificar."
EXITO = (
    "¡Listo, Distribuidora Pérez S.R.L.! Tu respuesta a la consulta CON-00000001 quedó "
    "registrada. Gracias."
)
CERRAR = "Ya podés cerrar esta pestaña"
FALLA = "No se pudo registrar la respuesta. Intentá nuevamente."
CANCELADA = (
    "No se envió ninguna respuesta. Podés volver a usar el enlace hasta el 20/11/2026 a las "
    "10:30."
)
COLUMNAS = ["Producto", "Cantidad solicitada", "¿Disponible?", "Precio unitario", "Precio total"]
DETALLE = "CON-00000001 de Distribuidora Pérez S.R.L."


# ---------------------------------------------------------------------------- ayudas


def abrir(cliente, codigo=CODIGO_PEREZ):
    """Abre el enlace."""
    return cliente.get(reverse(URL_RESPONDER, args=[codigo]))


def enviar(cliente, nombre, enviados, codigo=CODIGO_PEREZ):
    """Envía un botón de la página (pedido de HTMX)."""
    return cliente.post(reverse(nombre, args=[codigo]), enviados, HTTP_HX_REQUEST="true")


def datos(marcas, precios=None, **extra):
    """
    Lo que envía la página: el botón marcado en cada producto ("si" o "no"; los
    que no están en marcas no se envían) y el precio unitario escrito.
    """
    enviados = {f"disponible_{codigo}": marca for codigo, marca in marcas.items()}
    for codigo, precio in (precios or {}).items():
        enviados[f"precio_{codigo}"] = precio
    enviados.update(extra)
    return enviados


SOLO_MARTILLO = datos({"MAR001": "si", "CLV001": "no"}, {"MAR001": "1500.00"})
LOS_DOS = datos({"MAR001": "si", "CLV001": "si"}, {"MAR001": "1500.00", "CLV001": "900.50"})
NINGUNO = datos({"MAR001": "no", "CLV001": "no"})


def pagina(respuesta):
    """El HTML que recibe el proveedor."""
    assert respuesta.status_code == 200
    return respuesta.content.decode()


def legible(fragmento):
    """
    El texto visible de un fragmento, en minúsculas y con los espacios
    unificados. Las etiquetas que solo resaltan una palabra (span) se quitan sin
    separar: "¡Listo, <span>Pérez</span>!" se lee "¡listo, pérez!".
    """
    sin_resaltados = re.sub(r"</?span(?:\s[^>]*)?>", "", fragmento.lower())
    sin_etiquetas = re.sub(r"<[^>]+>", " ", sin_resaltados)
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).strip()


def texto(respuesta):
    return legible(pagina(respuesta))


def dice(respuesta, mensaje):
    return mensaje.lower() in texto(respuesta)


def fila_html(respuesta, codigo):
    """El HTML de la fila de la tabla del producto con ese código."""
    [fila] = [
        fila
        for fila in re.findall(r"<tr\b.*?</tr>", pagina(respuesta), re.S)
        if f"({codigo.lower()})" in legible(fila)
    ]
    return fila


def fila_dice(respuesta, codigo, mensaje):
    return mensaje.lower() in legible(fila_html(respuesta, codigo))


def fuera_de_las_filas(respuesta):
    """El texto de la página sin las filas de los productos (lo de arriba y abajo)."""
    return legible(re.sub(r"<tbody\b.*?</tbody>", " ", pagina(respuesta), flags=re.S))


class LectorDeTabla(HTMLParser):
    """Lee los encabezados, las celdas de cada fila del cuerpo y los campos."""

    def __init__(self):
        super().__init__()
        self.encabezados = []
        self.filas = []
        self.campos = []
        self._en_cuerpo = False
        self._fila = None
        self._celda = None

    def handle_starttag(self, etiqueta, atributos):
        if etiqueta == "input":
            self.campos.append(dict(atributos))
        elif etiqueta == "tbody":
            self._en_cuerpo = True
        elif etiqueta == "tr" and self._en_cuerpo:
            self._fila = []
        elif etiqueta in ("td", "th"):
            self._celda = []

    def handle_endtag(self, etiqueta):
        if etiqueta == "tbody":
            self._en_cuerpo = False
        elif etiqueta == "tr" and self._fila is not None:
            self.filas.append(self._fila)
            self._fila = None
        elif etiqueta in ("td", "th") and self._celda is not None:
            contenido = " ".join("".join(self._celda).split())
            if self._fila is not None:
                self._fila.append(contenido)
            elif etiqueta == "th":
                self.encabezados.append(contenido)
            self._celda = None

    def handle_data(self, dato):
        if self._celda is not None:
            self._celda.append(dato)


def tabla(respuesta):
    lector = LectorDeTabla()
    lector.feed(pagina(respuesta))
    return lector


def campos(respuesta, nombre):
    """Los campos con ese nombre."""
    return [c for c in tabla(respuesta).campos if c.get("name") == nombre]


def ocultos(respuesta):
    """Los datos que la confirmación reenvía ocultos hasta "Aceptar" (sin el token)."""
    encontrados = {}
    for atributos in tabla(respuesta).campos:
        if atributos.get("type") == "hidden" and atributos.get("name") != "csrfmiddlewaretoken":
            encontrados.setdefault(atributos["name"], []).append(atributos.get("value"))
    return encontrados


def es_confirmacion(respuesta):
    """La ventana de confirmación, que se abre sobre la página."""
    return respuesta.headers.get("HX-Retarget") == "#modal-contenedor" and dice(respuesta, CONFIRMA)


def solo_el_mensaje(respuesta, mensaje):
    """La página muestra solo ese mensaje, sin la tabla ni los botones."""
    return (
        dice(respuesta, mensaje)
        and "<table" not in pagina(respuesta)
        and ("<button" not in pagina(respuesta))
    )


@pytest.fixture
def proveedor():
    """El navegador del proveedor: sin sesión."""
    return Client()


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


# ############################################################################
# 29. LA PÁGINA DEL ENLACE — CU-33 pasos 1 a 3, CO-128, D-954, D-956, D-957
# ############################################################################


@pytest.mark.django_db
class TestLaPagina:
    def test_la_pagina(self, proveedor, consulta_uno, anuncios):
        """[CP-1734]"""
        with freeze_time(REFERENCIA):
            respuesta = abrir(proveedor)

        contenido = pagina(respuesta)
        assert re.search(r"<title>\s*Respuesta - Gama\s*</title>", contenido)
        assert '<aside class="sidebar"' not in contenido
        assert dice(respuesta, "Responder consulta CON-00000001")
        assert dice(respuesta, "Distribuidora Pérez S.R.L.")
        assert dice(respuesta, "Necesitamos reponer stock.")
        assert dice(respuesta, "Podés responder hasta el 20/11/2026 a las 10:30")
        assert [e.lower() for e in tabla(respuesta).encabezados] == [c.lower() for c in COLUMNAS]
        assert [fila[:2] for fila in tabla(respuesta).filas] == [
            ["Martillo carpintero (MAR001)", "20"],
            ["Caja de clavos 2 pulgadas (CLV001)", "5"],
        ]
        assert dice(respuesta, "Total de la respuesta: $ 0,00")
        assert re.search(r"<button[^>]*>\s*enviar respuesta\s*</button>", contenido.lower())
        # Cancelar es un enlace, como en la reserva (respuesta del autor, 18/11/2026).
        assert re.search(r"<a\b[^>]*>\s*cancelar\s*</a>", contenido.lower())
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO
        assert anuncios == []

    def test_la_tabla_y_el_script(self, proveedor, consulta_uno):
        """[CP-1735]"""
        with freeze_time(REFERENCIA):
            respuesta = abrir(proveedor)

        for codigo, cantidad in (("MAR001", "20"), ("CLV001", "5")):
            botones = campos(respuesta, f"disponible_{codigo}")
            assert sorted((b.get("type"), b.get("value")) for b in botones) == [
                ("radio", "no"),
                ("radio", "si"),
            ]
            assert all("checked" not in b for b in botones)
            [precio] = campos(respuesta, f"precio_{codigo}")
            assert "disabled" in precio
            fila = fila_html(respuesta, codigo)
            # El total no se escribe: no hay ningún otro campo en la fila.
            assert set(re.findall(r'name="([^"]+)"', fila)) == {
                f"disponible_{codigo}",
                f"precio_{codigo}",
            }
            # La cantidad solicitada, para que el script calcule el total.
            assert re.search(rf'data-[a-z-]+="{cantidad}"', fila)
        assert [fila[-1] for fila in tabla(respuesta).filas] == ["—", "—"]
        assert "js/responder.js" in pagina(respuesta)

    @pytest.mark.parametrize("caso", ["inexistente", "ya_respondido", "vencido"])
    def test_un_enlace_que_no_se_puede_usar(self, proveedor, consulta_uno, caso):
        """[CP-1736]"""
        codigo, ahora, mensaje = {
            "inexistente": (CODIGO_INEXISTENTE, REFERENCIA, NO_VALIDO),
            "ya_respondido": (CODIGO_PEREZ, REFERENCIA, USADO),
            "vencido": (CODIGO_LOPEZ, en_hora(20, 10, 31), VENCIDO),
        }[caso]
        if caso == "ya_respondido":
            with freeze_time(REFERENCIA):
                enviar(proveedor, URL_APLICAR, NINGUNO)

        with freeze_time(ahora):
            respuesta = abrir(proveedor, codigo)

        assert solo_el_mensaje(respuesta, mensaje)


# ############################################################################
# 30. LOS ERRORES DE LA PÁGINA — CU-33 paso 5, excepción 5, D-958
# ############################################################################


@pytest.mark.django_db
class TestLosErrores:
    def test_sin_marcar_la_disponibilidad(self, proveedor, consulta_uno):
        """[CP-1737]"""
        enviados = datos({"MAR001": "si"}, {"MAR001": "1500.00"})
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, enviados)

        assert not es_confirmacion(respuesta)
        assert fila_dice(respuesta, "CLV001", SIN_DISPONIBILIDAD)
        assert not fila_dice(respuesta, "MAR001", SIN_DISPONIBILIDAD)
        [si] = [b for b in campos(respuesta, "disponible_MAR001") if b.get("value") == "si"]
        assert "checked" in si
        [precio] = campos(respuesta, "precio_MAR001")
        assert Decimal(precio.get("value")) == Decimal("1500.00")
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    @pytest.mark.parametrize(
        "precio, mensaje",
        [
            ("", "El precio unitario es obligatorio."),
            ("mil", "El precio unitario debe ser un número."),
            ("0", "El precio debe ser mayor a 0."),
            ("-5", "El precio debe ser mayor a 0."),
            ("10.555", "El precio admite hasta dos decimales."),
            ("100000000", "El precio no puede superar 99.999.999,99."),
        ],
        ids=["vacio", "texto", "cero", "negativo", "tres_decimales", "mayor_al_maximo"],
    )
    def test_los_errores_del_precio_unitario(self, proveedor, consulta_uno, precio, mensaje):
        """[CP-1738]"""
        enviados = datos({"MAR001": "si", "CLV001": "no"}, {"MAR001": precio})
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, enviados)

        assert not es_confirmacion(respuesta)
        assert fila_dice(respuesta, "MAR001", mensaje)
        [escrito] = campos(respuesta, "precio_MAR001")
        assert escrito.get("value", "") == precio
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    def test_el_total_de_un_producto_demasiado_grande(self, proveedor, consulta_grande):
        """[CP-1739] paso 1"""
        enviados = datos({"MAR001": "si", "CLV001": "no"}, {"MAR001": "1000"})
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, enviados)

        assert not es_confirmacion(respuesta)
        assert fila_dice(respuesta, "MAR001", "El precio total no puede superar 99.999.999,99.")
        assert respuesta_de(CODIGO_PEREZ).estado == "Pendiente"

    def test_la_suma_de_la_respuesta_demasiado_grande(self, proveedor, consulta_grande):
        """[CP-1739] paso 2"""
        enviados = datos({"MAR001": "si", "CLV001": "si"}, {"MAR001": "999.99", "CLV001": "1000"})
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, enviados)

        assert not es_confirmacion(respuesta)
        assert "el total de la respuesta no puede superar 99.999.999,99." in fuera_de_las_filas(
            respuesta
        )
        assert respuesta_de(CODIGO_PEREZ).estado == "Pendiente"

    def test_lo_que_el_servidor_no_recibe(self, proveedor, consulta_uno):
        """[CP-1740]"""
        enviados = datos(
            {"MAR001": "si", "CLV001": "no"},
            {"MAR001": "1500.00", "CLV001": "900.50"},
            total_MAR001="1.00",
        )
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, enviados)

        assert es_confirmacion(respuesta)
        assert dice(respuesta, "1 de 2 productos disponibles — Total: $ 30.000,00")


# ############################################################################
# 31. LA CONFIRMACIÓN — CU-33 paso 4, D-959
# ############################################################################


@pytest.mark.django_db
class TestLaConfirmacion:
    def test_enviar_respuesta_pide_la_confirmacion(self, proveedor, consulta_uno):
        """[CP-1741]"""
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, SOLO_MARTILLO)

        assert es_confirmacion(respuesta)
        assert dice(respuesta, "1 de 2 productos disponibles — Total: $ 30.000,00")
        assert dice(respuesta, "Aceptar") and dice(respuesta, "Cancelar")
        enviados = ocultos(respuesta)
        assert enviados["disponible_MAR001"] == ["si"]
        assert [Decimal(v) for v in enviados["precio_MAR001"]] == [Decimal("1500.00")]
        assert enviados["disponible_CLV001"] == ["no"]
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    def test_sin_productos_disponibles(self, proveedor, consulta_uno):
        """[CP-1742]"""
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_CONFIRMAR, NINGUNO)

        assert es_confirmacion(respuesta)
        assert dice(respuesta, "Sin productos disponibles")
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO


# ############################################################################
# 32. EL REGISTRO DE LA RESPUESTA — CU-33 pasos 4 a 6, CO-129, CO-130, RNF-10,
#     D-955, D-956, D-960
# ############################################################################


@pytest.mark.django_db
class TestElRegistro:
    def test_aceptar_registra_y_anuncia(self, proveedor, consulta_uno, anuncios):
        """[CP-1743]"""
        with freeze_time(REFERENCIA):
            respuesta = enviar(proveedor, URL_APLICAR, LOS_DOS)

        assert dice(respuesta, EXITO)
        assert dice(respuesta, CERRAR)
        assert re.search(r">\s*distribuidora pérez s\.r\.l\.\s*<", pagina(respuesta).lower())
        assert "<table" not in pagina(respuesta)
        assert como_quedo(CODIGO_PEREZ) == (
            "Respondida",
            REFERENCIA,
            Decimal("34502.50"),
            [
                ("MAR001", 20, True, Decimal("1500.00"), Decimal("30000.00")),
                ("CLV001", 5, True, Decimal("900.50"), Decimal("4502.50")),
            ],
        )
        assert anuncios == [
            {
                "usuario": None,
                "operacion": "Respuesta de consulta",
                "detalle": DETALLE,
                "exito": True,
                "error": None,
            }
        ]
        assert Consulta.objects.get().estado == "Pendiente"

        with freeze_time(REFERENCIA):
            assert solo_el_mensaje(abrir(proveedor), USADO)

    def test_respondido_desde_otra_pestana_entre_los_pasos(self, proveedor, consulta_uno):
        """[CP-1744] paso 1"""
        with freeze_time(REFERENCIA):
            assert es_confirmacion(enviar(proveedor, URL_CONFIRMAR, NINGUNO))
            enviar(Client(), URL_APLICAR, SOLO_MARTILLO)
            otra_pestana = como_quedo(CODIGO_PEREZ)
            respuesta = enviar(proveedor, URL_APLICAR, NINGUNO)

        assert solo_el_mensaje(respuesta, USADO)
        assert como_quedo(CODIGO_PEREZ) == otra_pestana
        assert otra_pestana[2] == Decimal("30000.00")

    def test_vencido_entre_los_pasos(self, proveedor, consulta_uno):
        """[CP-1744] paso 2"""
        with freeze_time(en_hora(20, 10, 29)):
            assert es_confirmacion(enviar(proveedor, URL_CONFIRMAR, NINGUNO, CODIGO_LOPEZ))
        with freeze_time(en_hora(20, 10, 31)):
            respuesta = enviar(proveedor, URL_APLICAR, NINGUNO, CODIGO_LOPEZ)

        assert solo_el_mensaje(respuesta, VENCIDO)
        assert como_quedo(CODIGO_LOPEZ) == PENDIENTE_UNO

    @pytest.mark.parametrize(
        "alterados, codigo, mensaje",
        [
            (
                datos({"MAR001": "si"}, {"MAR001": "1500.00"}),
                "CLV001",
                SIN_DISPONIBILIDAD,
            ),
            (
                datos({"MAR001": "si", "CLV001": "no"}, {"MAR001": "0"}),
                "MAR001",
                "El precio debe ser mayor a 0.",
            ),
        ],
        ids=["sin_disponibilidad", "precio_cero"],
    )
    def test_aceptar_con_datos_alterados(self, proveedor, consulta_uno, alterados, codigo, mensaje):
        """[CP-1745]"""
        with freeze_time(REFERENCIA):
            assert es_confirmacion(enviar(proveedor, URL_CONFIRMAR, SOLO_MARTILLO))
            respuesta = enviar(proveedor, URL_APLICAR, alterados)

        assert fila_dice(respuesta, codigo, mensaje)
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    def test_falla_inesperada_al_registrar(self, proveedor, consulta_uno, anuncios):
        """[CP-1746]"""
        with freeze_time(REFERENCIA):
            with patch.object(
                RespuestaProveedor, "save", side_effect=DatabaseError("conexión perdida")
            ):
                respuesta = enviar(proveedor, URL_APLICAR, SOLO_MARTILLO)

            assert dice(respuesta, FALLA)
            assert len(tabla(respuesta).filas) == 2
            assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO
            assert anuncios == [
                {
                    "usuario": None,
                    "operacion": "Respuesta de consulta",
                    "detalle": DETALLE,
                    "exito": False,
                    "error": "conexión perdida",
                }
            ]
            # El enlace se puede volver a usar.
            assert len(tabla(abrir(proveedor)).filas) == 2


# ############################################################################
# 33. CANCELAR — D-959
# ############################################################################


@pytest.mark.django_db
class TestCancelar:
    def test_cancelar_no_gasta_el_enlace(self, proveedor, consulta_uno, anuncios):
        """[CP-1747]"""
        with freeze_time(REFERENCIA):
            respuesta = proveedor.get(reverse(URL_CANCELAR, args=[CODIGO_PEREZ]))

            assert solo_el_mensaje(respuesta, CANCELADA)
            assert dice(respuesta, CERRAR)
            assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO
            assert anuncios == []
            assert len(tabla(abrir(proveedor)).filas) == 2


# ############################################################################
# 34. SEGURIDAD DE LA PÁGINA — D-962 (como CP-929)
# ############################################################################


@pytest.mark.django_db
class TestSeguridad:
    def test_sin_el_token_de_seguridad_se_rechaza(self, consulta_uno):
        """[CP-1748]"""
        navegador = Client(enforce_csrf_checks=True)
        with freeze_time(REFERENCIA):
            for nombre in (URL_CONFIRMAR, URL_APLICAR):
                assert enviar(navegador, nombre, NINGUNO).status_code == 403

        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO


# ############################################################################
# 35. LOS RECORRIDOS COMPLETOS — CU-32, CU-33, D-962
# ############################################################################


@pytest.fixture
def direccion_del_sistema(settings):
    """La dirección del sistema, fija: con ella se arma el enlace del correo."""
    settings.URL_DEL_SISTEMA = DIRECCION


def enlace_del_correo(direccion):
    """El código del enlace del correo que recibió esa dirección."""
    [correo] = [c for c in mail.outbox if c.to == [direccion]]
    return ENLACE.search(correo.body).group(1)


@pytest.mark.django_db
class TestRecorridos:
    def test_de_la_consulta_manual_a_la_respuesta_guardada(
        self,
        gerente,  # noqa: F811
        perez,
        lopez,
        martillo_y_clavos,  # noqa: F811
        proveedor,
        direccion_del_sistema,
        django_capture_on_commit_callbacks,
    ):
        """[CP-1749]"""
        martillo, clavos = martillo_y_clavos
        lista = datos_consulta([perez, lopez], [(martillo, 20), (clavos, 5)])
        creada = en_hora(18, 10, 30)

        # Paso 1: el gerente hace la consulta por sus ventanas.
        with freeze_time(creada):
            assert pedido(gerente, URL_NUEVA).status_code == 200
            assert pedido(gerente, URL_PRODUCTOS, datos_consulta([perez, lopez])).status_code == 200
            assert pedido(gerente, URL_CONFIRMAR_CONSULTA, lista).status_code == 200
            with django_capture_on_commit_callbacks(execute=True):
                aplicar_consulta(gerente, lista)
        assert Consulta.objects.get().cod_consulta == "CON-00000001"
        assert sorted(c.to[0] for c in mail.outbox) == ["contacto@lopez.com", "ventas@perez.com.ar"]

        # Paso 2: Pérez, sin sesión, abre el enlace de su correo.
        codigo = enlace_del_correo("ventas@perez.com.ar")
        with freeze_time(REFERENCIA):
            pagina_del_enlace = abrir(proveedor, codigo)
            assert dice(pagina_del_enlace, "CON-00000001")
            assert [fila[:2] for fila in tabla(pagina_del_enlace).filas] == [
                ["Martillo carpintero (MAR001)", "20"],
                ["Caja de clavos 2 pulgadas (CLV001)", "5"],
            ]

            # Paso 3: responde.
            assert es_confirmacion(enviar(proveedor, URL_CONFIRMAR, SOLO_MARTILLO, codigo))
            enviar(proveedor, URL_APLICAR, SOLO_MARTILLO, codigo)

        perez_responde = RespuestaProveedor.objects.get(proveedor=perez)
        assert (perez_responde.estado, perez_responde.precio_total_consulta) == (
            "Respondida",
            Decimal("30000.00"),
        )
        assert RespuestaProveedor.objects.get(proveedor=lopez).estado == "Pendiente"

        # Paso 4: la consulta sigue pendiente en la pestaña de las consultas.
        with freeze_time(REFERENCIA):
            gerente.force_login(Consulta.objects.get().usuario)
            pantalla = gerente.get(reverse(URL_CONSULTAS))
        assert "con-00000001" in texto(pantalla)
        assert Consulta.objects.get().estado == "Pendiente"

    def test_recorrido_completo_de_la_respuesta_de_una_consulta(
        self, proveedor, consulta_uno, direccion_del_sistema, anuncios  # noqa: F811
    ):
        """[CP-1750]"""
        from apps.proveedores.tasks import enviar_correos_de_consulta

        # Paso 1: se mandan los correos de la consulta; Pérez abre su enlace.
        with freeze_time(en_hora(18, 10, 30)):
            enviar_correos_de_consulta(consulta_uno.pk)
        codigo = enlace_del_correo("ventas@perez.com.ar")
        with freeze_time(REFERENCIA):
            respuesta = abrir(proveedor, codigo)
            assert [fila[:2] for fila in tabla(respuesta).filas] == [
                ["Martillo carpintero (MAR001)", "20"],
                ["Caja de clavos 2 pulgadas (CLV001)", "5"],
            ]

            # Paso 2: marca la disponibilidad y los precios, y pide la confirmación.
            respuesta = enviar(proveedor, URL_CONFIRMAR, LOS_DOS, codigo)
            assert es_confirmacion(respuesta)
            assert dice(respuesta, "Total: $ 34.502,50")
            assert (
                RespuestaProveedor.objects.get(
                    proveedor__correo_proveedor="ventas@perez.com.ar"
                ).estado
                == "Pendiente"
            )

            # Paso 3: acepta.
            respuesta = enviar(proveedor, URL_APLICAR, LOS_DOS, codigo)
            assert dice(respuesta, CERRAR)

            # Paso 4: el enlace ya no vale.
            assert solo_el_mensaje(abrir(proveedor, codigo), USADO)

        respondida = RespuestaProveedor.objects.get(
            proveedor__correo_proveedor="ventas@perez.com.ar"
        )
        assert (respondida.estado, respondida.precio_total_consulta) == (
            "Respondida",
            Decimal("34502.50"),
        )
        assert [a["operacion"] for a in anuncios] == ["Respuesta de consulta"]
