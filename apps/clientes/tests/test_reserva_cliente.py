"""
Pruebas de la página de reserva que abre el enlace del correo de la promoción
(CU-113, CU-79, RNF-09) — Gestión Gama.

Pruebas de integración: cada una usa la página con el cliente de pruebas de
Django, sin iniciar sesión, como lo haría el navegador del cliente, y verifica
lo que recibe, lo que queda en la base y lo que se anuncia.

Fuentes: CU-113, CU-79, CO-131 a CO-133, el DSS de CU-113 y los DSD de CO-131 a
CO-133, RNF-09, RNF-10, las imágenes de la página y del mensaje final aportadas
por el autor y las decisiones del autor D-465 a D-478 (y D-479 para la reserva
que se registra).

Del código existente no se toma nada nuevo: los nombres de las direcciones, de
los datos enviados y del formulario que la página entrega a la plantilla son
los de D-466, D-471 y D-472.

Fronteras simuladas (D-478):
  - la fecha y la hora se fijan;
  - lo que cambia entre dos pasos se cambia en la base entre los dos pedidos;
  - base de datos: para simular una falla inesperada, el guardado de la reserva
    lanza DatabaseError;
  - el script de la página no se ejecuta (D-470).
"""

import html
import re
from datetime import date
from decimal import Decimal
from html.parser import HTMLParser
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.clientes.models import Cliente, EnlaceReserva
from apps.clientes.tests.conftest import (
    CODIGO_CEMENTO,
    CODIGO_LATEX,
    CODIGO_VERANO,
    cambiar_producto,
    en_hora,
    guardar_enlace,
    huella,
    sin_avisos,
)
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorPlazo
from apps.inventario.models import ProductoEmpaquetado
from apps.ventas.models import Reserva

URL_RESERVAR = "clientes:reservar"  # la tabla
URL_CONFIRMAR = "clientes:confirmar_reserva"  # "Realizar reserva": valida y pide la confirmación
URL_APLICAR = "clientes:aplicar_reserva"  # "Aceptar": registra
URL_CANCELAR = "clientes:cancelar_reserva"

FEBRERO = en_hora(2026, 2, 15, 10)
NOVIEMBRE = en_hora(2026, 11, 10, 10)

NO_VALIDO = "El enlace no es válido."
EXPIRO = "El enlace expiró: pasaron más de 24 horas desde su envío."
USADO = "El enlace ya fue utilizado para realizar una reserva."
NO_DISPONIBLE = "La promoción ya no está disponible."
CAMBIARON = "Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla."
NINGUNO = "Seleccioná al menos un producto."
CONFIRMA = "¿Estás seguro de que querés realizar la reserva?"
EXITO = (
    "¡Listo, Carlos! Tu reserva RVA-00000001 quedó registrada. "
    "Te esperamos en Gama para retirarla. Tu reserva queda disponible durante 48 horas."
)
CERRAR = "Ya podés cerrar esta pestaña"
FALLA = "No se pudo registrar la reserva. Intentá nuevamente."
COLUMNAS = [
    "Nombre",
    "Precio",
    "Desc. %",
    "Precio c. descuento",
    "Disponible",
    "Cantidad a reservar",
    "Total",
    "¿Reservar?",
]

# Lo que la página muestra de cada producto y envía para compararlo (D-472).
MOSTRADOS_VERANO = {"TOR001": ("2240.00", "20"), "TOR002": ("1050.32", "20")}
MOSTRADOS_LATEX = {"LAT004": ("2240.00", "25")}
MOSTRADOS_CEMENTO = {"CEM001F": ("89.60", "40")}


# ---------------------------------------------------------------------------- ayudas


def abrir(cliente, codigo=CODIGO_VERANO):
    """Abre el enlace."""
    return cliente.get(reverse(URL_RESERVAR, args=[codigo]))


def enviar(cliente, nombre, datos, codigo=CODIGO_VERANO):
    """Envía un botón de la página (pedido de HTMX)."""
    return cliente.post(reverse(nombre, args=[codigo]), datos, HTTP_HX_REQUEST="true")


def datos(marcados, sin_marcar=None, mostrados=MOSTRADOS_VERANO):
    """
    Lo que envía la página: los productos marcados y su cantidad, la cantidad
    escrita en las filas sin marcar y lo mostrado de cada producto.
    """
    enviados = {"producto": list(marcados)}
    for codigo, cantidad in {**(sin_marcar or {}), **marcados}.items():
        enviados[f"cantidad_{codigo}"] = cantidad
    for codigo, (precio, porcentaje) in mostrados.items():
        enviados[f"precio_{codigo}"] = precio
        enviados[f"porcentaje_{codigo}"] = porcentaje
    return enviados


def pagina(respuesta):
    """El HTML que recibe el cliente."""
    return respuesta.content.decode()


def texto(respuesta):
    """
    El texto visible (sin etiquetas), en minúsculas y con los espacios unificados.
    Las etiquetas que solo resaltan una palabra dentro de una frase (span) se
    quitan sin separar: "¡Listo, <span>Carlos</span>!" se lee "¡listo, carlos!".
    """
    sin_resaltados = re.sub(r"</?span(?:\s[^>]*)?>", "", pagina(respuesta).lower())
    sin_etiquetas = re.sub(r"<[^>]+>", " ", sin_resaltados)
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).strip()


def dice(respuesta, mensaje):
    return mensaje.lower() in texto(respuesta)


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


def filas(respuesta):
    """Las celdas de cada fila de productos."""
    return tabla(respuesta).filas


def campo(respuesta, nombre, valor=None):
    """El campo con ese nombre (y ese valor, si se indica)."""
    encontrados = [
        atributos
        for atributos in tabla(respuesta).campos
        if atributos.get("name") == nombre and (valor is None or atributos.get("value") == valor)
    ]
    assert len(encontrados) == 1, (nombre, valor, encontrados)
    return encontrados[0]


def ocultos(respuesta):
    """Los datos que la confirmación reenvía ocultos hasta "Aceptar" (sin el token)."""
    encontrados = {}
    for atributos in tabla(respuesta).campos:
        if atributos.get("type") == "hidden" and atributos.get("name") != "csrfmiddlewaretoken":
            encontrados.setdefault(atributos["name"], []).append(atributos.get("value"))
    return encontrados


def errores(respuesta):
    """Errores del formulario que muestra la página, por campo."""
    return respuesta.context["form"].errors


def generales(respuesta):
    return list(respuesta.context["form"].non_field_errors())


def enlace(codigo=CODIGO_VERANO):
    return EnlaceReserva.objects.get(codigo_enlace=huella(codigo))


def sin_reserva(codigo=CODIGO_VERANO):
    """No se registró ninguna reserva y el enlace sigue sin usar."""
    return not Reserva.objects.exists() and enlace(codigo).fecha_hora_uso is None


def producto(codigo):
    return ProductoEmpaquetado.objects.get(cod_producto=codigo)


@pytest.fixture
def cliente():
    """El navegador del cliente: sin sesión."""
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
# 10. APERTURA DEL ENLACE DE RESERVA — CU-113, CO-131, D-466 a D-469
# ############################################################################


@pytest.mark.django_db
class TestAperturaDelEnlace:
    @freeze_time(FEBRERO)
    def test_la_pagina_de_un_descuento_por_plazo(self, cliente, verano, anuncios):
        """[CP-908]"""
        respuesta = abrir(cliente)

        assert respuesta.status_code == 200
        assert '<aside class="sidebar"' not in pagina(respuesta)
        assert dice(respuesta, "Realizar reserva")
        assert dice(respuesta, 'Promoción "Verano": 20 % de descuento hasta el 31/03/2026')
        assert [encabezado.lower() for encabezado in tabla(respuesta).encabezados] == [
            columna.lower() for columna in COLUMNAS
        ]
        assert [fila[:5] for fila in filas(respuesta)] == [
            ["Caja de tornillos 6x40", "$2.240,00", "20 %", "$1.792,00", "30"],
            ["Caja de tornillos 8x60", "$1.050,32", "20 %", "$840,26", "12"],
        ]
        assert re.search(r"<button[^>]*>\s*realizar reserva\s*</button>", pagina(respuesta).lower())
        assert dice(respuesta, "Cancelar")
        assert sin_reserva()
        assert anuncios == []

    @freeze_time(NOVIEMBRE)
    def test_la_pagina_de_un_descuento_por_expiracion(self, cliente, latex, cemento):
        """[CP-909]"""
        respuesta = abrir(cliente, CODIGO_LATEX)
        assert dice(respuesta, 'Promoción "Vencimiento latex": 25 % de descuento')
        assert dice(
            respuesta,
            "10 unidades de este producto vencerán el 12/11 "
            "20 unidades de este producto vencerán el 15/11",
        )
        assert not dice(respuesta, "30/12")
        assert [fila[:5] for fila in filas(respuesta)] == [
            ["Latex interior 4 L", "$2.240,00", "25 %", "$1.680,00", "30"]
        ]

        respuesta = abrir(cliente, CODIGO_CEMENTO)
        assert dice(respuesta, "37,5 kg de este producto vencerán el 12/11")
        assert not dice(respuesta, "30/12")
        assert [fila[1:5] for fila in filas(respuesta)] == [
            ["$89,60 el kg", "40 %", "$53,76 el kg", "37,5 kg"]
        ]

        cambiar_producto(latex.producto, cant_stock=Decimal("51"))
        with sin_avisos():
            latex.producto.cargar_lotes(
                [
                    (Decimal("20"), date(2026, 11, 15)),
                    (Decimal("1"), date(2026, 11, 12)),
                    (Decimal("30"), date(2026, 12, 30)),
                ],
                fecha=date(2026, 11, 10),
            )
        respuesta = abrir(cliente, CODIGO_LATEX)
        assert dice(respuesta, "1 unidad de este producto vencerá el 12/11")
        assert filas(respuesta)[0][4] == "21"

    @freeze_time(FEBRERO)
    def test_productos_que_no_se_muestran(self, cliente, verano, datos_tornillos):
        """[CP-910]"""
        for codigo, nombre, cambios in [
            ("ARA001", "Arandela plana 8 mm", {"precio_venta": Decimal("150.00")}),
            ("TOR003", "Caja de tornillos 10x80", {"baja": True}),
            ("TOR004", "Caja de tornillos 4x30", {"precio_venta": Decimal("0.00")}),
            ("TOR005", "Caja de tornillos 5x50", {"cant_stock": Decimal("0")}),
        ]:
            nuevo = ProductoEmpaquetado.crear(
                **dict(datos_tornillos, nombre=nombre, cod_producto=codigo)
            )
            cambiar_producto(nuevo, **cambios)
            verano.productos.add(nuevo)

        respuesta = abrir(cliente)

        assert [fila[0] for fila in filas(respuesta)] == [
            "Arandela plana 8 mm",
            "Caja de tornillos 6x40",
            "Caja de tornillos 8x60",
        ]

    @freeze_time(FEBRERO)
    def test_un_enlace_que_no_es_valido(self, cliente, verano, carlos, anuncios):
        """[CP-911]"""
        respuesta = abrir(cliente, "un-codigo-que-no-existe")
        assert dice(respuesta, NO_VALIDO)
        assert filas(respuesta) == []

        EnlaceReserva.objects.update(enviado=False)
        respuesta = abrir(cliente)
        assert dice(respuesta, NO_VALIDO)
        assert filas(respuesta) == []

        EnlaceReserva.objects.update(enviado=True)
        Cliente.objects.get(pk=carlos.pk).dar_baja()
        respuesta = abrir(cliente)
        assert dice(respuesta, NO_VALIDO)
        assert filas(respuesta) == []
        assert not dice(respuesta, "Realizar reserva")

        assert sin_reserva()
        assert anuncios == []

    def test_un_enlace_vencido(self, cliente, verano):
        """[CP-912]"""
        with freeze_time(en_hora(2026, 2, 16, 9)):
            assert len(filas(abrir(cliente))) == 2

        with freeze_time(en_hora(2026, 2, 16, 9, 1)):
            respuesta = abrir(cliente)
        assert dice(respuesta, EXPIRO)
        assert filas(respuesta) == []

    def test_un_enlace_ya_utilizado(self, cliente, verano):
        """[CP-913]"""
        EnlaceReserva.objects.update(fecha_hora_uso=en_hora(2026, 2, 15, 9, 30))

        for momento in (FEBRERO, en_hora(2026, 2, 17, 10)):
            with freeze_time(momento):
                respuesta = abrir(cliente)
            assert dice(respuesta, USADO)
            assert filas(respuesta) == []

    def test_la_promocion_ya_no_esta_disponible(self, cliente, verano, latex):
        """[CP-914]"""
        with freeze_time(FEBRERO):
            verano.desactivar()
            respuesta = abrir(cliente)
            assert dice(respuesta, NO_DISPONIBLE)
            assert filas(respuesta) == []

            with sin_avisos():
                DescPorPlazo.objects.get(pk=verano.pk).activar()
            for codigo in ("TOR001", "TOR002"):
                cambiar_producto(producto(codigo), cant_stock=Decimal("0"))
            respuesta = abrir(cliente)
            assert dice(respuesta, NO_DISPONIBLE)
            assert filas(respuesta) == []

            DescPorPlazo.objects.get(pk=verano.pk).dar_baja()
            respuesta = abrir(cliente)
            assert dice(respuesta, NO_DISPONIBLE)
            assert filas(respuesta) == []

        cambiar_producto(latex.producto, cant_stock=Decimal("30"))
        with sin_avisos():
            latex.producto.cargar_lotes(
                [(Decimal("30"), date(2026, 12, 30))], fecha=date(2026, 11, 10)
            )
        with freeze_time(NOVIEMBRE):
            respuesta = abrir(cliente, CODIGO_LATEX)
        assert dice(respuesta, NO_DISPONIBLE)
        assert filas(respuesta) == []
        assert sin_reserva() and sin_reserva(CODIGO_LATEX)


# ############################################################################
# 11. LA TABLA Y EL SCRIPT — D-469, D-470, D-477
# ############################################################################


@pytest.mark.django_db
class TestTablaYScript:
    @freeze_time(FEBRERO)
    def test_valores_iniciales_y_datos_para_el_script(self, cliente, verano):
        """[CP-915]"""
        respuesta = abrir(cliente)

        for codigo, precio, porcentaje in [
            ("TOR001", "2240.00", "20"),
            ("TOR002", "1050.32", "20"),
        ]:
            casilla = campo(respuesta, "producto", codigo)
            assert casilla.get("type") == "checkbox"
            assert "checked" not in casilla
            cantidad = campo(respuesta, f"cantidad_{codigo}")
            assert cantidad.get("value") == "1"
            assert "disabled" in cantidad
            assert campo(respuesta, f"precio_{codigo}").get("value") == precio
            assert campo(respuesta, f"porcentaje_{codigo}").get("value") == porcentaje
        assert [fila[6] for fila in filas(respuesta)] == ["$1.792,00", "$840,26"]
        assert dice(respuesta, "Total de la reserva: $0,00")
        assert "reservar.js" in pagina(respuesta)
        assert campo(respuesta, "csrfmiddlewaretoken")
        assert re.findall(r'(?:src|href)\s*=\s*["\'](?:https?:)?//', pagina(respuesta)) == []


# ############################################################################
# 12. VALIDACIÓN DE LA RESERVA — CU-113 paso 5 y excepción 5, D-471, D-472
# ############################################################################


@pytest.mark.django_db
class TestValidacionDeLaReserva:
    @freeze_time(FEBRERO)
    def test_sin_productos_seleccionados(self, cliente, verano):
        """[CP-916]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({}))

        assert generales(respuesta) == [NINGUNO]
        assert dice(respuesta, NINGUNO)
        assert not dice(respuesta, CONFIRMA)
        assert len(filas(respuesta)) == 2
        assert sin_reserva()

    @freeze_time(FEBRERO)
    @pytest.mark.parametrize(
        "cantidad, mensaje",
        [
            ("", "La cantidad es obligatoria."),
            ("0", "La cantidad debe ser mayor a 0."),
            ("-2", "La cantidad debe ser mayor a 0."),
        ],
        ids=["vacia", "cero", "negativa"],
    )
    def test_cantidad_vacia_en_cero_o_negativa(self, cliente, verano, cantidad, mensaje):
        """[CP-917]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": cantidad}))

        assert errores(respuesta)["cantidad_TOR001"] == [mensaje]
        assert dice(respuesta, mensaje)
        assert "checked" in campo(respuesta, "producto", "TOR001")
        assert campo(respuesta, "cantidad_TOR001").get("value", "") == cantidad
        assert not dice(respuesta, CONFIRMA)
        assert sin_reserva()

    def test_cantidades_enteras_y_con_decimales(self, cliente, verano, cemento):
        """[CP-918]"""
        with freeze_time(FEBRERO):
            respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2.5"}))
        assert errores(respuesta)["cantidad_TOR001"] == [
            "La cantidad de este producto debe ser entera."
        ]

        with freeze_time(NOVIEMBRE):
            respuesta = enviar(
                cliente,
                URL_CONFIRMAR,
                datos({"CEM001F": "0.5"}, mostrados=MOSTRADOS_CEMENTO),
                CODIGO_CEMENTO,
            )
            assert dice(respuesta, CONFIRMA)

            respuesta = enviar(
                cliente,
                URL_CONFIRMAR,
                datos({"CEM001F": "1.255"}, mostrados=MOSTRADOS_CEMENTO),
                CODIGO_CEMENTO,
            )
        assert errores(respuesta)["cantidad_CEM001F"] == ["La cantidad admite hasta dos decimales."]
        assert sin_reserva() and sin_reserva(CODIGO_CEMENTO)

    def test_mas_de_lo_disponible(self, cliente, verano, latex, cemento):
        """[CP-919]"""
        with freeze_time(FEBRERO):
            respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR002": "13"}))
            assert errores(respuesta)["cantidad_TOR002"] == ["No hay unidades suficientes: hay 12."]

            respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR002": "12"}))
            assert dice(respuesta, CONFIRMA)

        with freeze_time(NOVIEMBRE):
            respuesta = enviar(
                cliente,
                URL_CONFIRMAR,
                datos({"LAT004": "31"}, mostrados=MOSTRADOS_LATEX),
                CODIGO_LATEX,
            )
            assert errores(respuesta)["cantidad_LAT004"] == ["No hay unidades suficientes: hay 30."]

            respuesta = enviar(
                cliente,
                URL_CONFIRMAR,
                datos({"CEM001F": "38"}, mostrados=MOSTRADOS_CEMENTO),
                CODIGO_CEMENTO,
            )
            assert errores(respuesta)["cantidad_CEM001F"] == [
                "No hay unidades suficientes: hay 37,5 kg."
            ]
        assert not Reserva.objects.exists()

    @freeze_time(FEBRERO)
    def test_las_filas_sin_marcar_y_los_datos_ajenos_se_ignoran(self, cliente, verano):
        """[CP-920]"""
        enviados = datos({"TOR001": "2"}, sin_marcar={"TOR002": "abc"})
        for extra in ({}, {"desconocido": "valor"}):
            respuesta = enviar(cliente, URL_CONFIRMAR, {**enviados, **extra})

            assert dice(respuesta, CONFIRMA)
            assert ocultos(respuesta)["producto"] == ["TOR001"]
            assert "cantidad_TOR002" not in ocultos(respuesta)
        assert sin_reserva()

    @freeze_time(FEBRERO)
    def test_los_datos_de_la_promocion_cambiaron(self, cliente, verano):
        """[CP-921]"""
        # Paso 1: cambió el precio de venta de un producto marcado.
        abrir(cliente)
        cambiar_producto(producto("TOR001"), precio_venta=Decimal("2300.00"))
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2"}))
        assert dice(respuesta, CAMBIARON)
        assert not dice(respuesta, CONFIRMA)
        assert filas(respuesta)[0][1] == "$2.300,00"
        assert "checked" in campo(respuesta, "producto", "TOR001")
        assert campo(respuesta, "cantidad_TOR001").get("value") == "2"
        cambiar_producto(producto("TOR001"), precio_venta=Decimal("2240.00"))

        # Paso 2: cambió el porcentaje.
        with sin_avisos():
            DescPorPlazo.objects.get(pk=verano.pk).modificar("Verano", 25)
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2"}))
        assert dice(respuesta, CAMBIARON)
        assert filas(respuesta)[0][2] == "25 %"
        with sin_avisos():
            DescPorPlazo.objects.get(pk=verano.pk).modificar("Verano", 20)

        # Paso 3: un producto marcado ya no se ofrece.
        cambiar_producto(producto("TOR002"), baja=True)
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR002": "1"}))
        assert dice(respuesta, CAMBIARON)
        assert [fila[0] for fila in filas(respuesta)] == ["Caja de tornillos 6x40"]
        cambiar_producto(producto("TOR002"), baja=False)

        # Paso 4: cambió un producto sin marcar.
        cambiar_producto(producto("TOR002"), precio_venta=Decimal("1100.00"))
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2"}))
        assert dice(respuesta, CONFIRMA)
        cambiar_producto(producto("TOR002"), precio_venta=Decimal("1050.32"))

        # Paso 5: el precio mostrado que se envía no es el actual.
        alterados = dict(MOSTRADOS_VERANO, TOR001=("2000.00", "20"))
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2"}, mostrados=alterados))
        assert dice(respuesta, CAMBIARON)
        assert not dice(respuesta, CONFIRMA)

        assert sin_reserva()


# ############################################################################
# 13. CONFIRMACIÓN Y REGISTRO DE LA RESERVA — CU-113, CU-79, RNF-09,
#     D-467, D-472 a D-474, D-476
# ############################################################################


@pytest.mark.django_db
class TestConfirmacionYRegistro:
    @freeze_time(FEBRERO)
    def test_realizar_reserva_pide_la_confirmacion(self, cliente, verano):
        """[CP-922]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2", "TOR002": "3"}))

        assert dice(respuesta, CONFIRMA)
        assert dice(respuesta, "Total: $6.104,77")
        assert dice(respuesta, "Aceptar") and dice(respuesta, "Cancelar")
        enviados = ocultos(respuesta)
        assert enviados["producto"] == ["TOR001", "TOR002"]
        assert [Decimal(valor) for valor in enviados["cantidad_TOR001"]] == [Decimal("2")]
        assert [Decimal(valor) for valor in enviados["cantidad_TOR002"]] == [Decimal("3")]
        # Cancelar solo cierra la confirmación: no pide nada al servidor.
        assert re.search(
            r'<button type="button"[^>]*>\s*cancelar\s*</button>', pagina(respuesta).lower()
        )
        assert sin_reserva()

    @freeze_time(FEBRERO)
    def test_aceptar_registra_la_reserva(self, cliente, verano, carlos, anuncios):
        """[CP-923]"""
        enviados = datos({"TOR001": "2", "TOR002": "3"})
        respuesta = enviar(cliente, URL_APLICAR, enviados)

        reserva = Reserva.objects.get()
        assert (
            reserva.cod_reserva,
            reserva.cliente,
            reserva.estado,
            reserva.fecha_hora_reservado,
            reserva.subtotal,
            reserva.descuento_total,
            reserva.precio_total,
        ) == (
            "RVA-00000001",
            carlos,
            "Pendiente",
            FEBRERO,
            Decimal("7630.96"),
            Decimal("1526.19"),
            Decimal("6104.77"),
        )
        assert enlace().fecha_hora_uso == FEBRERO
        assert dice(respuesta, EXITO)
        assert dice(respuesta, CERRAR)
        assert re.search(r">\s*carlos\s*<", pagina(respuesta).lower())  # el nombre, resaltado
        assert "<button" not in pagina(respuesta).lower()
        assert filas(respuesta) == []
        assert anuncios == [
            {
                "usuario": None,
                "operacion": "Nueva reserva",
                "detalle": "RVA-00000001 de Carlos Benítez (28.456.789)",
                "exito": True,
                "error": None,
            }
        ]

        respuesta = abrir(cliente)
        assert dice(respuesta, USADO)
        assert filas(respuesta) == []

        respuesta = enviar(cliente, URL_APLICAR, enviados)
        assert dice(respuesta, USADO)
        assert Reserva.objects.count() == 1

    @freeze_time(FEBRERO)
    def test_al_aceptar_algo_cambio(self, cliente, verano, anuncios):
        """[CP-924]"""
        dos_y_tres = datos({"TOR001": "2", "TOR002": "3"})
        assert dice(enviar(cliente, URL_CONFIRMAR, dos_y_tres), CONFIRMA)
        cambiar_producto(producto("TOR002"), cant_stock=Decimal("2"))
        respuesta = enviar(cliente, URL_APLICAR, dos_y_tres)
        assert errores(respuesta)["cantidad_TOR002"] == ["No hay unidades suficientes: hay 2."]
        assert len(filas(respuesta)) == 2
        cambiar_producto(producto("TOR002"), cant_stock=Decimal("12"))

        dos = datos({"TOR001": "2"})
        assert dice(enviar(cliente, URL_CONFIRMAR, dos), CONFIRMA)
        cambiar_producto(producto("TOR001"), precio_venta=Decimal("2300.00"))
        respuesta = enviar(cliente, URL_APLICAR, dos)
        assert dice(respuesta, CAMBIARON)
        assert filas(respuesta)[0][1] == "$2.300,00"
        cambiar_producto(producto("TOR001"), precio_venta=Decimal("2240.00"))

        assert dice(enviar(cliente, URL_CONFIRMAR, dos), CONFIRMA)
        verano.desactivar()
        respuesta = enviar(cliente, URL_APLICAR, dos)
        assert dice(respuesta, NO_DISPONIBLE)
        assert filas(respuesta) == []

        assert sin_reserva()
        assert anuncios == []

    def test_el_enlace_deja_de_valer_entre_los_pasos(self, cliente, verano, carlos):
        """[CP-925]"""
        dos = datos({"TOR001": "2"})
        with freeze_time(FEBRERO):
            abrir(cliente)
        with freeze_time(en_hora(2026, 2, 16, 9, 1)):
            respuesta = enviar(cliente, URL_CONFIRMAR, dos)
        assert dice(respuesta, EXPIRO)
        assert filas(respuesta) == []

        with freeze_time(FEBRERO):
            assert dice(enviar(cliente, URL_CONFIRMAR, dos), CONFIRMA)
            otra_pestana = Client()
            assert dice(enviar(otra_pestana, URL_APLICAR, datos({"TOR002": "1"})), "¡Listo")
            respuesta = enviar(cliente, URL_APLICAR, dos)
        assert dice(respuesta, USADO)
        [reserva] = Reserva.objects.all()
        assert [item.cod_producto for item in reserva.items.all()] == ["TOR002"]

    @freeze_time(FEBRERO)
    def test_el_cliente_dado_de_baja_entre_los_pasos(self, cliente, verano, carlos):
        """[CP-925] paso 3"""
        dos = datos({"TOR001": "2"})
        assert dice(enviar(cliente, URL_CONFIRMAR, dos), CONFIRMA)
        Cliente.objects.get(pk=carlos.pk).dar_baja()

        respuesta = enviar(cliente, URL_APLICAR, dos)

        assert dice(respuesta, NO_VALIDO)
        assert sin_reserva()

    @freeze_time(FEBRERO)
    def test_falla_inesperada_al_registrar(self, cliente, verano, anuncios):
        """[CP-926]"""
        with patch.object(Reserva, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": "2"}))

        assert dice(respuesta, FALLA)
        assert sin_reserva()
        assert anuncios == [
            {
                "usuario": None,
                "operacion": "Nueva reserva",
                "detalle": "Carlos Benítez (28.456.789)",
                "exito": False,
                "error": "conexión perdida",
            }
        ]

    @freeze_time(FEBRERO)
    def test_aceptar_con_datos_alterados(self, cliente, verano):
        """[CP-927]"""
        respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": "50"}))
        assert errores(respuesta)["cantidad_TOR001"] == ["No hay unidades suficientes: hay 30."]

        ajeno = datos({"TOR001": "2", "TOR009": "1"})
        ajeno.update({"precio_TOR009": "100.00", "porcentaje_TOR009": "20"})
        respuesta = enviar(cliente, URL_APLICAR, ajeno)
        assert dice(respuesta, CAMBIARON)

        respuesta = enviar(cliente, URL_APLICAR, datos({}))
        assert generales(respuesta) == [NINGUNO]

        assert sin_reserva()

    @freeze_time(FEBRERO)
    def test_aceptar_con_valores_que_no_se_pueden_leer(self, cliente, verano):
        """[CP-927] pasos 4 a 6"""
        for cantidad in ("abc", "NaN"):
            respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": cantidad}))
            assert errores(respuesta)["cantidad_TOR001"] == ["La cantidad debe ser un número."]

        respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": "1e999999"}))
        assert errores(respuesta)["cantidad_TOR001"] == ["No hay unidades suficientes: hay 30."]

        for precio in ("abc", "NaN"):
            alterados = dict(MOSTRADOS_VERANO, TOR001=(precio, "20"))
            respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": "2"}, mostrados=alterados))
            assert dice(respuesta, CAMBIARON)

        assert sin_reserva()

    @freeze_time(FEBRERO)
    def test_algo_cambia_justo_antes_de_registrar(self, cliente, verano, carlos, anuncios):
        """[CP-936]"""
        original = EnlaceReserva.reservar

        def antes_de_registrar(cambio):
            """El registro, con el cambio hecho en la base justo antes (después de validar)."""

            def reservar(*args, **kwargs):
                cambio()
                return original(*args, **kwargs)

            return patch.object(EnlaceReserva, "reservar", side_effect=reservar)

        def baja_el_stock():
            cambiar_producto(producto("TOR002"), cant_stock=Decimal("2"))

        def cambia_el_precio():
            cambiar_producto(producto("TOR001"), precio_venta=Decimal("2300.00"))

        def baja_del_cliente():
            Cliente.objects.get(pk=carlos.pk).dar_baja()

        dos_y_tres = datos({"TOR001": "2", "TOR002": "3"})
        with antes_de_registrar(baja_el_stock):
            respuesta = enviar(cliente, URL_APLICAR, dos_y_tres)
        assert respuesta.status_code == 200
        assert errores(respuesta)["cantidad_TOR002"] == ["No hay unidades suficientes: hay 2."]
        assert len(filas(respuesta)) == 2
        cambiar_producto(producto("TOR002"), cant_stock=Decimal("12"))

        dos = datos({"TOR001": "2"})
        with antes_de_registrar(cambia_el_precio):
            respuesta = enviar(cliente, URL_APLICAR, dos)
        assert dice(respuesta, CAMBIARON)
        assert filas(respuesta)[0][1] == "$2.300,00"
        cambiar_producto(producto("TOR001"), precio_venta=Decimal("2240.00"))

        with antes_de_registrar(baja_del_cliente):
            respuesta = enviar(cliente, URL_APLICAR, dos)
        assert dice(respuesta, NO_VALIDO)
        assert filas(respuesta) == []

        assert sin_reserva()
        assert anuncios == []


# ############################################################################
# 14. CANCELAR — D-467, D-475
# ############################################################################


@pytest.mark.django_db
class TestCancelar:
    @freeze_time(FEBRERO)
    def test_cancelar_no_gasta_el_enlace(self, cliente, verano, anuncios):
        """[CP-928]"""
        respuesta = cliente.get(reverse(URL_CANCELAR, args=[CODIGO_VERANO]))
        assert dice(
            respuesta,
            "No se realizó ninguna reserva. Podés volver a usar el enlace hasta el 16/02/2026 "
            "a las 09:00.",
        )
        assert dice(respuesta, CERRAR)
        assert filas(respuesta) == []
        assert sin_reserva()
        assert anuncios == []

        assert len(filas(abrir(cliente))) == 2

        enviar(cliente, URL_APLICAR, datos({"TOR001": "2"}))
        respuesta = cliente.get(reverse(URL_CANCELAR, args=[CODIGO_VERANO]))
        assert dice(respuesta, USADO)


# ############################################################################
# 15. SEGURIDAD DE LA PÁGINA — D-477
# ############################################################################


@pytest.mark.django_db
class TestSeguridad:
    @freeze_time(FEBRERO)
    def test_sin_el_token_de_seguridad_se_rechaza(self, verano):
        """[CP-929]"""
        navegador = Client(enforce_csrf_checks=True)
        for nombre in (URL_CONFIRMAR, URL_APLICAR):
            respuesta = enviar(navegador, nombre, datos({"TOR001": "2"}))
            assert respuesta.status_code == 403
        assert sin_reserva()


# ############################################################################
# 16. EL ENLACE REEMPLAZADO — D-582
# ############################################################################

REEMPLAZADO = "El enlace ya no es válido: te enviamos uno más nuevo para esta promoción."


@pytest.mark.django_db
class TestEnlaceReemplazado:
    @freeze_time(FEBRERO)
    def test_la_pagina_de_un_enlace_reemplazado(self, cliente, verano, carlos):
        """[CP-1140]"""
        assert filas(abrir(cliente)) != []

        guardar_enlace(carlos, verano, "codigo-nuevo", en_hora(2026, 2, 15, 10))

        dos = datos({"TOR001": "2"})
        respuestas = {
            nombre: enviar(cliente, nombre, dos) for nombre in (URL_CONFIRMAR, URL_APLICAR)
        }
        respuestas[URL_CANCELAR] = cliente.get(reverse(URL_CANCELAR, args=[CODIGO_VERANO]))
        for nombre, respuesta in respuestas.items():
            assert dice(respuesta, REEMPLAZADO), nombre
            assert filas(respuesta) == [], nombre
        assert not Reserva.objects.exists()

        assert filas(abrir(cliente, "codigo-nuevo")) != []


# ############################################################################
# 19. CAJA BLANCA DE LAS OPERACIONES — D-921
# ############################################################################


@pytest.mark.django_db
class TestCajaBlancaReserva:
    @freeze_time(FEBRERO)
    def test_el_registro_la_rechaza_y_el_enlace_tampoco_vale(
        self, cliente, verano, carlos, anuncios
    ):
        """[CP-1651]"""
        original = EnlaceReserva.reservar

        def reservar(*args, **kwargs):
            """El stock baja justo antes del registro; el cliente, justo después del rechazo."""
            cambiar_producto(producto("TOR002"), cant_stock=Decimal("2"))
            try:
                return original(*args, **kwargs)
            finally:
                Cliente.objects.get(pk=carlos.pk).dar_baja()

        with patch.object(EnlaceReserva, "reservar", side_effect=reservar):
            respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": "2", "TOR002": "3"}))

        assert respuesta.status_code == 200
        assert dice(respuesta, NO_VALIDO)
        assert filas(respuesta) == []
        assert sin_reserva()
        assert anuncios == []


# ############################################################################
# 21. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-79, CU-113, D-950
# ############################################################################


class TestRecorridoCompletoDeLaReserva:
    @freeze_time(FEBRERO)
    def test_recorrido_completo_del_alta_de_una_reserva(self, cliente, verano, carlos, anuncios):
        """[CP-1705]"""
        from apps.ventas.tests.test_cancelacion_automatica import guardar_reserva

        laura = Cliente.crear(
            "Laura", "Fernández", "33210987", "laura.fernandez@correo.com", "3758465522"
        )
        primera = guardar_reserva(1, laura, [(producto("TOR002"), verano, "4", None)])
        Reserva.objects.filter(pk=primera.pk).update(
            fecha_hora_reservado=en_hora(2026, 2, 15, 9, 30)
        )

        # La página ofrece TOR002 sin las unidades de la otra reserva.
        assert [fila[:5] for fila in filas(abrir(cliente))][1][4] == "8"

        respuesta = enviar(cliente, URL_APLICAR, datos({"TOR001": "2", "TOR002": "3"}))

        reserva = Reserva.objects.get(cod_reserva="RVA-00000002")
        assert (
            reserva.cliente,
            reserva.estado,
            reserva.fecha_hora_reservado,
            reserva.subtotal,
            reserva.descuento_total,
            reserva.precio_total,
        ) == (
            carlos,
            "Pendiente",
            FEBRERO,
            Decimal("7630.96"),
            Decimal("1526.19"),
            Decimal("6104.77"),
        )
        assert [
            (
                i.cod_producto,
                i.nombre_producto,
                i.tipo_producto,
                i.cantidad,
                i.descuento.nombre_desc,
            )
            for i in reserva.items.order_by("pk")
        ] == [
            ("TOR001", "Caja de tornillos 6x40", "Empaquetado", Decimal("2"), "Verano"),
            ("TOR002", "Caja de tornillos 8x60", "Empaquetado", Decimal("3"), "Verano"),
        ]
        assert (producto("TOR001").cant_stock, producto("TOR002").cant_stock) == (30, 12)
        assert enlace().fecha_hora_uso == FEBRERO
        assert dice(respuesta, "quedó registrada")
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (None, "Nueva reserva", True)
        ]
        from apps.ventas.servicios import unidades_reservadas

        assert producto("TOR002").cant_stock - unidades_reservadas(producto("TOR002")) == 5

    @freeze_time(FEBRERO)
    def test_recorrido_completo_de_la_reserva_de_productos_del_cliente(
        self, cliente, verano, carlos
    ):
        """[CP-1709]"""
        from apps.clientes.tasks import enviar_promocion

        # 1. Llega el correo de la promoción y Carlos abre su enlace.
        enviar_promocion(verano.pk)
        [correo] = mail.outbox
        codigo = re.search(r"/clientes/reservar/([^/\s]+)/", correo.body).group(1)
        pagina_del_enlace = abrir(cliente, codigo)
        assert dice(pagina_del_enlace, "Verano") and dice(pagina_del_enlace, "hasta el 31/03")
        assert [fila[:5] for fila in filas(pagina_del_enlace)] == [
            ["Caja de tornillos 6x40", "$2.240,00", "20 %", "$1.792,00", "30"],
            ["Caja de tornillos 8x60", "$1.050,32", "20 %", "$840,26", "12"],
        ]

        # 2. "Realizar reserva": la confirmación con el total, sin registrar.
        confirmacion = enviar(cliente, URL_CONFIRMAR, datos({"TOR001": "2"}), codigo=codigo)
        assert dice(confirmacion, CONFIRMA)
        assert dice(confirmacion, "Total: $3.584,00")
        assert sin_reserva(codigo)

        # 3. "Aceptar": la reserva pendiente y el mensaje.
        registrada = enviar(cliente, URL_APLICAR, datos({"TOR001": "2"}), codigo=codigo)
        reserva = Reserva.objects.get()
        assert (reserva.cod_reserva, reserva.cliente, reserva.estado) == (
            "RVA-00000001",
            carlos,
            "Pendiente",
        )
        assert [(i.cod_producto, i.cantidad) for i in reserva.items.all()] == [
            ("TOR001", Decimal("2"))
        ]
        assert dice(registrada, "quedó registrada")

        # 4. El enlace ya no sirve.
        assert dice(abrir(cliente, codigo), USADO)
        assert Reserva.objects.count() == 1
