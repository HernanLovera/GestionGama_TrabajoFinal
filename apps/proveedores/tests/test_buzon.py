"""
Pruebas de los catálogos que llegan por correo (CU-27, RF-08) — Gestión Gama.

El sistema revisa la casilla de los catálogos por IMAP (`revisar_catalogos`, en
apps/proveedores/buzon.py), con la tarea programada `revisar_catalogos_por_correo`
o con el comando `revisar_catalogos`: toma los correos no leídos, reconoce al
proveedor por el remitente, elige el catálogo adjunto y lo procesa como el
catálogo que se sube en la ventana (paso 4).

Fuentes: CU-27, RF-08, RNF-12 y las decisiones del autor D-847 a D-856.

La casilla es un servicio externo: se reemplaza por una casilla simulada
(`CasillaSimulada`), armada en cada prueba con sus correos, como el envío que
falla de clientes (D-464, D-855). Los correos se arman con la biblioteca
`email` de Python, con catálogos .xlsx y .csv reales. Los archivos que se
guardan van a una carpeta temporal, no a media/.
"""

import html
import imaplib
import logging
import re
from decimal import Decimal
from email.message import EmailMessage
from io import StringIO
from unittest.mock import patch

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.buzon import revisar_catalogos
from apps.proveedores.models import ArchivoExcel, CatalogoPrecios, Proveedor
from apps.proveedores.tasks import revisar_catalogos_por_correo
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .catalogos import TRES_PRODUCTOS, xlsx

pytestmark = pytest.mark.django_db

BLOQUEO = "proveedores:revisando_catalogos"
INESPERADO = "No se pudo procesar el catálogo por un error inesperado."
NUEVO = [
    ("TOR001", "Caja de tornillos 6x40", 990),
    ("CEM001", "Bolsa de cemento 25 kg", 8200),
    ("TOR003", "Caja de tornillos 10x80", 1500),
]


# ---------------------------------------------------------------------------- la casilla simulada


class CasillaSimulada:
    """
    Una casilla de correo con IMAP, en memoria. Reemplaza a imaplib.IMAP4_SSL:
    se la llama con el servidor y el puerto, como a la real, y responde a
    login, select, search, fetch, store, close y logout como un servidor IMAP.
    Cada correo es un mensaje completo, en bytes, y sabe si ya se leyó.
    """

    def __init__(self, *correos, falla=None):
        self.correos = [{"contenido": c, "leido": False} for c in correos]
        self.conexiones = []
        self.credenciales = None
        self.carpeta = None
        self.cerrada = False
        self.falla = falla
        self.al_buscar = None  # algo que hacer en medio de la revisión
        self.cortar_en = None  # el correo en el que se corta la conexión
        self.falla_al_cerrar = False

    def __call__(self, servidor, puerto=993, *args, **kwargs):
        if self.falla == "conexion":
            raise OSError("el servidor de correo no responde")
        self.conexiones.append((servidor, puerto))
        return self

    def login(self, usuario, contrasena):
        if self.falla == "credenciales":
            raise imaplib.IMAP4.error("[AUTHENTICATIONFAILED] Invalid credentials")
        self.credenciales = (usuario, contrasena)
        return "OK", [b"Logged in"]

    def select(self, carpeta="INBOX", readonly=False):
        self.carpeta = carpeta
        return "OK", [str(len(self.correos)).encode()]

    def search(self, charset, *criterios):
        if self.al_buscar:
            self.al_buscar()
        assert "UNSEEN" in " ".join(criterios)
        numeros = [str(i).encode() for i, c in enumerate(self.correos, 1) if not c["leido"]]
        return "OK", [b" ".join(numeros)]

    def fetch(self, numero, partes):
        if self.cortar_en == int(numero):
            raise OSError("se cortó la conexión con el servidor de correo")
        correo = self.correos[int(numero) - 1]
        if "PEEK" not in partes.upper():
            correo["leido"] = True  # como un servidor real: leerlo lo marca como leído
        encabezado = f"{int(numero)} (RFC822 {{{len(correo['contenido'])}}}".encode()
        return "OK", [(encabezado, correo["contenido"]), b")"]

    def store(self, numero, accion, banderas):
        if accion.startswith("+") and "\\Seen" in banderas:
            for parte in str(numero if isinstance(numero, str) else numero.decode()).split(","):
                self.correos[int(parte) - 1]["leido"] = True
        return "OK", [b""]

    def close(self):
        return "OK", [b""]

    def logout(self):
        if self.falla_al_cerrar:
            raise OSError("se cortó la conexión con el servidor de correo")
        self.cerrada = True
        return "BYE", [b""]

    def sin_leer(self):
        return [i for i, c in enumerate(self.correos, 1) if not c["leido"]]


def correo(remitente, adjuntos=(), en_el_cuerpo=(), asunto="Lista de precios"):
    """
    Un correo completo, en bytes: el remitente, el texto, los adjuntos
    (nombre, contenido) y las imágenes incrustadas en el cuerpo (como el logo de
    una firma).
    """
    mensaje = EmailMessage()
    mensaje["From"] = remitente
    mensaje["To"] = "catalogos@gama.com"
    mensaje["Subject"] = asunto
    mensaje.set_content("Les adjunto la lista de precios actualizada.")
    for nombre, contenido in adjuntos:
        mensaje.add_attachment(
            contenido, maintype="application", subtype="octet-stream", filename=nombre
        )
    for nombre, contenido in en_el_cuerpo:
        mensaje.add_attachment(
            contenido, maintype="image", subtype="png", filename=nombre, disposition="inline"
        )
    return mensaje.as_bytes()


def catalogo(filas=TRES_PRODUCTOS, nombre="lista.xlsx", **kwargs):
    """El contenido de un .xlsx con esos productos."""
    return xlsx(filas, nombre=nombre, **kwargs).read()


def items(proveedor):
    catalogo_guardado = CatalogoPrecios.objects.filter(proveedor=proveedor).first()
    if catalogo_guardado is None:
        return None
    return sorted(catalogo_guardado.items.values_list("cod_prod_prov", "precio_compra"))


def archivos(proveedor):
    return list(
        ArchivoExcel.objects.filter(proveedor=proveedor)
        .order_by("fecha_subida", "pk")
        .values_list("nombre_archivo", "mas_reciente")
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = str(tmp_path)
    return tmp_path


@pytest.fixture(autouse=True)
def configurada(settings):
    """La casilla de los catálogos, configurada (D-847)."""
    settings.CATALOGOS_IMAP_HOST = "imap.gama.com"
    settings.CATALOGOS_IMAP_PUERTO = 993
    settings.CATALOGOS_IMAP_USUARIO = "catalogos@gama.com"
    settings.CATALOGOS_IMAP_CONTRASENA = "clave-de-aplicacion"


@pytest.fixture(autouse=True)
def sin_bloqueo():
    cache.delete(BLOQUEO)
    yield
    cache.delete(BLOQUEO)


@pytest.fixture
def casilla(monkeypatch):
    """Instala una casilla simulada con esos correos en lugar de la real."""

    def instalar(*correos, falla=None):
        simulada = CasillaSimulada(*correos, falla=falla)
        monkeypatch.setattr(imaplib, "IMAP4_SSL", simulada)
        return simulada

    return instalar


@pytest.fixture
def avisos():
    """Todos los anuncios, también los de las observaciones del catálogo."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def anuncios(avisos):
    """
    Los anuncios sin los de las observaciones del catálogo (D-952): en estas
    pruebas el inventario no tiene los productos del catálogo, así que se
    avisarían siempre; las observaciones se prueban en su propia sección.
    """

    class SinObservaciones(list):
        def _filtrados(self):
            return [a for a in avisos if a["operacion"] != "Catálogo con observaciones"]

        def __iter__(self):
            return iter(self._filtrados())

        def __len__(self):
            return len(self._filtrados())

        def __getitem__(self, indice):
            return self._filtrados()[indice]

        def __eq__(self, otro):
            return self._filtrados() == otro

        def __repr__(self):
            return repr(self._filtrados())

    return SinObservaciones()


@pytest.fixture(autouse=True)
def inventario(productos_de_los_catalogos):
    """Los productos de los catálogos, en el inventario (D-952)."""


@pytest.fixture
def gerente(db):
    usuario = crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")
    mail.outbox.clear()
    return usuario


@pytest.fixture
def perez(db):
    proveedor = Proveedor.crear(
        "Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "Av. San Martín 1234, Salta", ""
    )
    with freeze_time("2026-11-10 12:00"):
        proveedor.cargar_catalogo(xlsx(TRES_PRODUCTOS))
    return proveedor


@pytest.fixture
def lopez(db):
    return Proveedor.crear("López Herramientas", "contacto@lopez.com", "", "")


@pytest.fixture
def gomez(db):
    """Un proveedor dado de baja."""
    proveedor = Proveedor.crear("Ferretera Gómez", "pedidos@gomez.com", "", "")
    proveedor.dar_baja()
    return proveedor


def operaciones(anuncios):
    return [a["operacion"] for a in anuncios]


# ############################################################################
# 16. CATÁLOGOS POR CORREO — CU-27, RF-08, D-847 a D-856
# ############################################################################


class TestUnCatalogoPorCorreo:
    def test_se_procesa_el_catalogo_del_proveedor(self, casilla, gerente, perez, anuncios):
        """[CP-1519]"""
        simulada = casilla(
            correo(
                "Ventas Pérez <VENTAS@Perez.com.ar>",
                [("lista_diciembre.xlsx", catalogo(NUEVO, "lista_diciembre.xlsx"))],
            )
        )

        revisados = revisar_catalogos()

        assert revisados == 1
        assert simulada.conexiones == [("imap.gama.com", 993)]
        assert simulada.credenciales == ("catalogos@gama.com", "clave-de-aplicacion")
        assert simulada.carpeta == "INBOX"
        assert simulada.sin_leer() == []
        assert simulada.cerrada
        # TOR002 no vino en el archivo: se conserva (D-952).
        assert [c for c, _ in items(perez)] == ["CEM001", "TOR001", "TOR002", "TOR003"]
        assert archivos(perez) == [("lista_perez.xlsx", False), ("lista_diciembre.xlsx", True)]
        assert anuncios == [
            {
                "usuario": None,
                "operacion": "Actualización de catálogo",
                "detalle": (
                    "Distribuidora Pérez S.R.L.: 1 nuevo (TOR003), 1 con el precio cambiado "
                    "(TOR001)"
                ),
                "exito": True,
                "error": None,
            }
        ]
        assert mail.outbox == []

    def test_un_catalogo_sin_cambios(self, casilla, perez, anuncios):
        """[CP-1520]"""
        simulada = casilla(
            correo("ventas@perez.com.ar", [("otra_copia.xlsx", catalogo(nombre="otra_copia.xlsx"))])
        )

        assert revisar_catalogos() == 1

        assert simulada.sin_leer() == []
        assert archivos(perez) == [("lista_perez.xlsx", True)]
        assert anuncios == []

    def test_un_nombre_de_archivo_con_tildes_y_espacios(self, casilla, lopez):
        """[CP-1521]"""
        nombre = "Lista de precios — noviembre ñandú.xlsx"
        casilla(correo("contacto@lopez.com", [(nombre, catalogo(nombre=nombre))]))

        revisar_catalogos()

        assert archivos(lopez) == [(nombre, True)]

    def test_la_extension_en_mayusculas(self, casilla, lopez):
        """[CP-1521] paso 2"""
        texto = "Codigo;Nombre;Precio\nTOR001;Caja de tornillos 6x40;990\n"
        casilla(correo("contacto@lopez.com", [("LISTA.CSV", texto.encode())]))

        revisar_catalogos()

        assert archivos(lopez) == [("LISTA.CSV", True)]


class TestLosCorreosQueNoSonCatalogos:
    def test_remitentes_que_no_son_proveedores_activos(self, casilla, perez, gomez, anuncios):
        """[CP-1522]"""
        simulada = casilla(
            correo("ofertas@publicidad.com", [("lista.xlsx", catalogo(NUEVO))]),
            correo("pedidos@gomez.com", [("lista.xlsx", catalogo(NUEVO))]),
        )
        antes = (items(perez), archivos(perez))

        assert revisar_catalogos() == 2

        assert simulada.sin_leer() == []
        assert (items(perez), archivos(perez)) == antes
        assert items(gomez) is None
        assert anuncios == []
        assert mail.outbox == []

    def test_correos_sin_un_catalogo_adjunto(self, casilla, gerente, perez, anuncios):
        """[CP-1523]"""
        simulada = casilla(
            correo("ventas@perez.com.ar"),
            correo("ventas@perez.com.ar", [("factura.pdf", b"%PDF-1.4"), ("lista.xls", b"xls")]),
            correo(
                "ventas@perez.com.ar",
                en_el_cuerpo=[("logo.png", b"\x89PNG")],
            ),
        )

        assert revisar_catalogos() == 3

        assert simulada.sin_leer() == []
        assert archivos(perez) == [("lista_perez.xlsx", True)]
        assert anuncios == []
        assert mail.outbox == []


class TestLosAdjuntos:
    def test_un_catalogo_entre_otros_adjuntos(self, casilla, perez, anuncios):
        """[CP-1524]"""
        texto = "Codigo;Nombre;Precio\nTOR001;Caja de tornillos 6x40;990\n"
        casilla(
            correo(
                "ventas@perez.com.ar",
                [("factura.pdf", b"%PDF-1.4"), ("lista.csv", texto.encode()), ("foto.jpg", b"jpg")],
                en_el_cuerpo=[("logo.png", b"\x89PNG")],
            )
        )

        revisar_catalogos()

        # Las filas que no vinieron se conservan (D-952).
        assert items(perez) == [("CEM001", 8200), ("TOR001", 990), ("TOR002", Decimal("1200.50"))]
        assert archivos(perez)[-1] == ("lista.csv", True)
        assert operaciones(anuncios) == ["Actualización de catálogo"]

    def test_mas_de_un_catalogo_adjunto(self, casilla, gerente, perez, anuncios):
        """[CP-1525]"""
        texto = "Codigo;Nombre;Precio\nTOR001;Caja;990\n"
        simulada = casilla(
            correo(
                "ventas@perez.com.ar",
                [("lista_a.xlsx", catalogo(NUEVO)), ("lista_b.csv", texto.encode())],
            )
        )
        antes = (items(perez), archivos(perez))

        revisar_catalogos()

        mensaje = (
            "El correo tiene más de un catálogo adjunto (.xlsx o .csv): debe enviarse uno solo."
        )
        assert simulada.sin_leer() == []
        assert (items(perez), archivos(perez)) == antes
        assert anuncios == [
            {
                "usuario": None,
                "operacion": "Catálogo rechazado",
                "detalle": f"Distribuidora Pérez S.R.L. (lista_a.xlsx, lista_b.csv): {mensaje}",
                "exito": True,
                "error": None,
            }
        ]
        assert len(mail.outbox) == 1
        assert mail.outbox[0].to == ["gerente@gama.com"]
        assert mail.outbox[0].subject == "Catálogo rechazado: Distribuidora Pérez S.R.L."
        assert mensaje in mail.outbox[0].body

    def test_un_catalogo_con_problemas(self, casilla, gerente, perez, anuncios):
        """[CP-1526]"""
        invalido = catalogo(NUEVO, "lista.xlsx", encabezados=("Codigo", "Nombre", "Costo"))
        casilla(correo("ventas@perez.com.ar", [("lista.xlsx", invalido)]))
        antes = (items(perez), archivos(perez))

        revisar_catalogos()

        assert (items(perez), archivos(perez)) == antes
        assert [(a["operacion"], a["detalle"], a["usuario"]) for a in anuncios] == [
            (
                "Catálogo rechazado",
                "Distribuidora Pérez S.R.L. (lista.xlsx): El catálogo tiene 1 problema: "
                "Falta la columna del precio.",
                None,
            )
        ]
        assert len(mail.outbox) == 1
        assert mail.outbox[0].body.strip() == (
            "No se pudo analizar el catálogo lista.xlsx del proveedor "
            "Distribuidora Pérez S.R.L.:\n\n"
            "El catálogo tiene 1 problema:\n"
            "- Falta la columna del precio.\n\n"
            "-Gama"
        )


class TestVariosCorreos:
    def test_se_procesan_en_el_orden_en_que_llegaron(self, casilla, perez, lopez, anuncios):
        """[CP-1527]"""
        segundo = [("TOR001", "Caja de tornillos 6x40", 1000)]
        simulada = casilla(
            correo("ventas@perez.com.ar", [("lista_1.xlsx", catalogo(NUEVO, "lista_1.xlsx"))]),
            correo("contacto@lopez.com", [("lopez.xlsx", catalogo(nombre="lopez.xlsx"))]),
            correo("ventas@perez.com.ar", [("lista_2.xlsx", catalogo(segundo, "lista_2.xlsx"))]),
        )

        assert revisar_catalogos() == 3

        assert simulada.sin_leer() == []
        # El último precio de TOR001; las demás filas se conservan (D-952).
        assert [(c, str(p)) for c, p in items(perez)] == [
            ("CEM001", "8200.00"),
            ("TOR001", "1000.00"),
            ("TOR002", "1200.50"),
            ("TOR003", "1500.00"),
        ]
        assert archivos(perez) == [
            ("lista_perez.xlsx", False),
            ("lista_1.xlsx", False),
            ("lista_2.xlsx", True),
        ]
        assert archivos(lopez) == [("lopez.xlsx", True)]
        assert operaciones(anuncios) == ["Actualización de catálogo"] * 3

    def test_solo_los_no_leidos(self, casilla, perez, anuncios):
        """[CP-1528]"""
        simulada = casilla(
            correo("ventas@perez.com.ar", [("vieja.xlsx", catalogo(NUEVO, "vieja.xlsx"))]),
        )
        simulada.correos[0]["leido"] = True

        assert revisar_catalogos() == 0

        assert archivos(perez) == [("lista_perez.xlsx", True)]
        assert anuncios == []


class TestLasFallas:
    def test_una_falla_inesperada_no_corta_la_revision(
        self, casilla, gerente, perez, lopez, anuncios, caplog
    ):
        """[CP-1529]"""
        simulada = casilla(
            correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]),
            correo("contacto@lopez.com", [("lopez.xlsx", catalogo(nombre="lopez.xlsx"))]),
        )
        antes = archivos(perez)

        with patch.object(ArchivoExcel, "save", side_effect=DatabaseError("conexión perdida")):
            assert revisar_catalogos() == 2

        assert simulada.sin_leer() == []
        assert archivos(perez) == antes
        assert archivos(lopez) == []
        # Cada falla: el aviso al gerente y el anuncio de la actualización
        # fallida (D-1174).
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            (
                "Catálogo rechazado",
                f"Distribuidora Pérez S.R.L. (lista.xlsx): {INESPERADO}",
                True,
            ),
            ("Actualización de catálogo", "Distribuidora Pérez S.R.L. (lista.xlsx)", False),
            ("Catálogo rechazado", f"López Herramientas (lopez.xlsx): {INESPERADO}", True),
            ("Actualización de catálogo", "López Herramientas (lopez.xlsx)", False),
        ]
        assert [c.subject for c in mail.outbox] == [
            "Catálogo rechazado: Distribuidora Pérez S.R.L.",
            "Catálogo rechazado: López Herramientas",
        ]
        assert INESPERADO in mail.outbox[0].body
        assert [r for r in caplog.records if r.levelno >= logging.ERROR]

    def test_una_falla_al_buscar_al_proveedor(self, casilla, perez, lopez, anuncios, caplog):
        """[CP-1529] paso 2"""
        simulada = casilla(
            correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]),
            correo("contacto@lopez.com", [("lopez.xlsx", catalogo(nombre="lopez.xlsx"))]),
        )
        antes = archivos(perez)
        buscar = Proveedor.objects.filter
        llamadas = []

        def falla_la_primera_vez(*args, **kwargs):
            llamadas.append(kwargs)
            if len(llamadas) == 1:
                raise DatabaseError("la base no responde")
            return buscar(*args, **kwargs)

        with patch.object(Proveedor.objects, "filter", side_effect=falla_la_primera_vez):
            assert revisar_catalogos() == 2

        assert simulada.sin_leer() == []
        assert archivos(perez) == antes
        assert archivos(lopez) == [("lopez.xlsx", True)]
        # No se sabe de qué proveedor era: queda en el log, sin avisar al gerente.
        assert operaciones(anuncios) == ["Actualización de catálogo"]
        assert [r for r in caplog.records if r.levelno >= logging.ERROR]

    @pytest.mark.parametrize("falla", ["conexion", "credenciales"])
    def test_no_se_puede_conectar_a_la_casilla(self, casilla, perez, anuncios, caplog, falla):
        """[CP-1530]"""
        casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]), falla=falla)

        assert revisar_catalogos() is None

        assert archivos(perez) == [("lista_perez.xlsx", True)]
        assert anuncios == []
        assert mail.outbox == []
        assert [r for r in caplog.records if r.levelno >= logging.ERROR]
        # El bloqueo no queda puesto: la revisión siguiente se hace.
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))
        assert revisar_catalogos() == 1
        assert simulada.sin_leer() == []

    def test_la_conexion_se_corta_a_mitad_de_la_revision(
        self, casilla, perez, lopez, anuncios, caplog
    ):
        """[CP-1530] paso 4"""
        simulada = casilla(
            correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]),
            correo("contacto@lopez.com", [("lopez.xlsx", catalogo(nombre="lopez.xlsx"))]),
        )
        simulada.cortar_en = 2

        assert revisar_catalogos() == 1

        assert simulada.sin_leer() == [2]  # queda para la revisión siguiente
        assert archivos(perez)[-1] == ("lista.xlsx", True)
        assert archivos(lopez) == []
        assert operaciones(anuncios) == ["Actualización de catálogo"]
        assert mail.outbox == []
        assert [r for r in caplog.records if r.levelno >= logging.ERROR]
        assert cache.get(BLOQUEO) is None

    def test_falla_al_cerrar_la_sesion(self, casilla, perez, caplog):
        """[CP-1530] paso 5"""
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))
        simulada.falla_al_cerrar = True

        assert revisar_catalogos() == 1

        assert simulada.sin_leer() == []
        assert archivos(perez)[-1] == ("lista.xlsx", True)
        assert [r for r in caplog.records if r.levelno >= logging.ERROR]

    def test_sin_la_casilla_configurada(self, casilla, settings, perez):
        """[CP-1531]"""
        settings.CATALOGOS_IMAP_HOST = ""
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))

        assert revisar_catalogos() is None

        assert simulada.conexiones == []
        assert simulada.sin_leer() == [1]


class TestElBloqueo:
    def test_una_revision_en_curso_bloquea_otra_hasta_30_minutos(self, casilla, perez):
        """[CP-1532]"""
        otras = []
        with freeze_time("2026-11-14 10:00") as reloj:
            simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))

            def en_medio_de_la_revision():
                # Mientras la primera revisión está en curso, empieza otra.
                if len(otras) == 0:
                    otras.append(revisar_catalogos())  # a los 0 minutos: bloqueada
                    reloj.tick(31 * 60)
                    otras.append(revisar_catalogos())  # a los 31 minutos: ya venció
                    reloj.tick(-31 * 60)

            simulada.al_buscar = en_medio_de_la_revision
            primera = revisar_catalogos()

        assert otras[0] is None
        assert otras[1] is not None
        assert primera is not None
        assert cache.get(BLOQUEO) is None  # al terminar, se libera

    def test_el_bloqueo_es_solo_de_la_revision_de_catalogos(self, casilla, perez):
        """[CP-1532] paso 3"""
        cache.set(BLOQUEO, True, 60)
        cache.set("otra:llave", "valor", 60)
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))

        assert revisar_catalogos() is None

        assert simulada.conexiones == []
        assert cache.get("otra:llave") == "valor"


class TestLaTareaYElComando:
    def test_la_tarea_programada_cada_5_minutos(self, casilla, perez):
        """[CP-1533]"""
        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.proveedores.tasks.revisar_catalogos_por_correo"
        ]
        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(minute="*/5")

        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))
        revisar_catalogos_por_correo.delay()
        assert simulada.sin_leer() == []
        assert archivos(perez)[-1] == ("lista.xlsx", True)

    def test_el_comando_revisar_catalogos(self, casilla, settings, perez):
        """[CP-1534]"""
        casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))
        salida = StringIO()
        call_command("revisar_catalogos", stdout=salida)
        assert salida.getvalue().strip() == "Correos revisados: 1."

        casilla()  # paso 3: la casilla, sin correos nuevos
        salida = StringIO()
        call_command("revisar_catalogos", stdout=salida)
        assert salida.getvalue().strip() == "Correos revisados: 0."

        settings.CATALOGOS_IMAP_HOST = ""
        salida = StringIO()
        call_command("revisar_catalogos", stdout=salida)
        assert salida.getvalue().strip() == (
            "No se revisó la casilla: no está configurada, hay otra revisión en curso o no "
            "se pudo conectar (el detalle queda en el registro)."
        )


# ############################################################################
# 26. EL BOTÓN "PROCESAR CORREOS" — D-901 a D-903
# ############################################################################
#
# Pruebas de integración: el botón de la pestaña de proveedores revisa la
# casilla en el momento, como el comando, y la pantalla se recarga con el
# resultado.

URL_PROVEEDORES = "proveedores:proveedores"
URL_PROCESAR = "proveedores:procesar_correos"
NO_SE_REVISO = (
    "no se revisó la casilla: no está configurada, hay otra revisión en curso o no se pudo "
    "conectar."
)


def procesar(cliente):
    """El botón "Procesar correos" (pedido de HTMX)."""
    return cliente.post(reverse(URL_PROCESAR), HTTP_HX_REQUEST="true")


def mensajes(cliente, clase):
    """Los mensajes de la pantalla de proveedores con ese estilo (modal-exito o modal-error)."""
    contenido = cliente.get(reverse(URL_PROVEEDORES)).content.decode().lower()
    return [
        re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m))).strip()
        for m in re.findall(rf'<div class="{clase}"[^>]*>(.*?)</div>', contenido, re.S)
    ]


@pytest.fixture
def con_el_gerente(client, gerente):
    """Una sesión del gerente: tiene el permiso de modificar proveedores."""
    client.force_login(gerente)
    return client


@pytest.fixture
def con_el_empleado(db):
    """Una sesión del empleado: ve los proveedores, pero no los modifica."""
    otro = Client()
    otro.force_login(crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="e@gama.com"))
    return otro


class TestElBotonProcesarCorreos:
    def test_el_boton_segun_el_permiso(self, con_el_gerente, con_el_empleado):
        """[CP-1623]"""
        contenido = con_el_gerente.get(reverse(URL_PROVEEDORES)).content.decode().lower()
        boton = re.search(
            r"<button\b[^>]*>(?:(?!</button>).)*procesar correos\s*</button>", contenido, re.S
        )
        assert boton, "falta el botón"
        etiqueta = re.match(r"<button\b[^>]*>", boton.group(0)).group(0)
        assert f'hx-post="{reverse(URL_PROCESAR)}"' in etiqueta
        assert 'hx-push-url="false"' in etiqueta
        # Debajo de "Consulta de disponibilidad": va después en la página.
        assert contenido.index("consulta de disponibilidad\n") < boton.start()

        del_empleado = con_el_empleado.get(reverse(URL_PROVEEDORES)).content.decode().lower()
        assert "procesar correos" not in del_empleado
        assert reverse(URL_PROCESAR) not in del_empleado

    def test_procesa_los_correos(self, con_el_gerente, casilla, perez, anuncios):
        """[CP-1624]"""
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))

        respuesta = procesar(con_el_gerente)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert simulada.sin_leer() == []
        assert archivos(perez)[-1] == ("lista.xlsx", True)
        # Se anuncia la actualización del catálogo, como siempre; el botón no se anuncia.
        assert operaciones(anuncios) == ["Actualización de catálogo"]
        assert mensajes(con_el_gerente, "modal-exito") == ["se revisó 1 correo."]

    @pytest.mark.parametrize(
        "cuantos, mensaje", [(0, "se revisaron 0 correos."), (2, "se revisaron 2 correos.")]
    )
    def test_la_cantidad_de_correos(self, con_el_gerente, casilla, perez, cuantos, mensaje):
        """[CP-1625]"""
        casilla(*[correo("otro@empresa.com", asunto=f"Consulta {n}") for n in range(cuantos)])

        procesar(con_el_gerente)

        assert mensajes(con_el_gerente, "modal-exito") == [mensaje]

    def test_sin_la_casilla_configurada(self, con_el_gerente, settings, casilla):
        """[CP-1626] paso 1"""
        settings.CATALOGOS_IMAP_HOST = ""

        respuesta = procesar(con_el_gerente)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert mensajes(con_el_gerente, "modal-error") == [NO_SE_REVISO]
        assert mensajes(con_el_gerente, "modal-exito") == []

    def test_con_otra_revision_en_curso(self, con_el_gerente, casilla, perez):
        """[CP-1626] paso 2"""
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))
        cache.add(BLOQUEO, True, 60)

        procesar(con_el_gerente)

        assert mensajes(con_el_gerente, "modal-error") == [NO_SE_REVISO]
        assert len(simulada.sin_leer()) == 1
        assert archivos(perez)[-1][0] == "lista_perez.xlsx"

    def test_sin_el_permiso_o_sin_sesion(self, client, con_el_empleado, casilla, perez):
        """[CP-1627]"""
        simulada = casilla(correo("ventas@perez.com.ar", [("lista.xlsx", catalogo(NUEVO))]))

        respuesta = procesar(con_el_empleado)
        assert "no tiene acceso para modificar proveedores." in respuesta.content.decode().lower()
        assert len(simulada.sin_leer()) == 1

        assert con_el_empleado.get(reverse(URL_PROCESAR)).status_code == 405
        assert client.post(reverse(URL_PROCESAR)).url.startswith(reverse("usuarios:login"))
        assert len(simulada.sin_leer()) == 1


# ############################################################################
# 27. EL CÓDIGO DEL PROVEEDOR Y LA COMPARACIÓN POR NOMBRE — D-952
# ############################################################################


class TestUnCatalogoPorCorreoConObservaciones:
    def test_un_catalogo_por_correo_con_observaciones(
        self, casilla, gerente, lopez, anuncios, avisos
    ):
        """[CP-1718]"""
        filas = [("LT-01", "Caja de tornillos 6x40", 950), ("LT-04", "Pincel 2 pulgadas", 300)]
        casilla(correo("contacto@lopez.com", [("lista.xlsx", catalogo(filas, "lista.xlsx"))]))

        assert revisar_catalogos() == 1

        guardado = CatalogoPrecios.objects.get(proveedor=lopez)
        assert sorted(guardado.items.values_list("cod_prod_prov", "cod_producto")) == [
            ("LT-01", "TOR001"),
            ("LT-04", ""),
        ]
        assert operaciones(anuncios) == ["Actualización de catálogo"]
        assert anuncios[0]["usuario"] is None
        [observaciones] = [a for a in avisos if a["operacion"] == "Catálogo con observaciones"]
        assert observaciones["usuario"] is None
        assert 'LT-04 "Pincel 2 pulgadas"' in observaciones["detalle"]
        [correo_al_gerente] = [
            c
            for c in mail.outbox
            if c.subject == "Observaciones del catálogo de López Herramientas"
        ]
        assert 'LT-04 "Pincel 2 pulgadas"' in correo_al_gerente.body


# ############################################################################
# EL RECORRIDO COMPLETO DE CU-27 — D-1298
# ############################################################################


class TestElRecorridoCompletoDelCatalogo:
    def test_recorrido_completo_del_analisis_de_un_catalogo(
        self, casilla, gerente, perez, avisos, django_capture_on_commit_callbacks
    ):
        """[CP-2264]"""
        from apps.notificaciones.models import UsuarioNotificacion

        anterior = ArchivoExcel.objects.get(proveedor=perez)
        # 1. Pérez manda su catálogo nuevo a la casilla: TOR001 con otro precio,
        # TOR002 y CEM001 iguales y TOR003, nuevo.
        nuevo = [
            ("TOR001", "Caja de tornillos 6x40", 990),
            ("TOR002", "Caja de tornillos 8x60", 1200.5),
            ("CEM001", "Bolsa de cemento 25 kg", 8200),
            ("TOR003", "Caja de tornillos 10x80", 1500),
        ]
        contenido = catalogo(nuevo, "lista_diciembre.xlsx")
        simulada = casilla(correo("ventas@perez.com.ar", [("lista_diciembre.xlsx", contenido)]))

        # La revisión programada de la casilla toma el correo y lo procesa.
        with freeze_time("2026-11-24 12:00"), django_capture_on_commit_callbacks(execute=True):
            revisar_catalogos_por_correo()

        # 2 y 3. Cada producto con su código, su nombre y su precio: el que cambió
        # tiene el precio nuevo; el que no estaba, se agrega.
        assert simulada.sin_leer() == []
        guardado = CatalogoPrecios.objects.get(proveedor=perez)
        assert sorted(
            guardado.items.values_list("cod_prod_prov", "nombre_producto", "precio_compra")
        ) == [
            ("CEM001", "Bolsa de cemento 25 kg", Decimal("8200.00")),
            ("TOR001", "Caja de tornillos 6x40", Decimal("990.00")),
            ("TOR002", "Caja de tornillos 8x60", Decimal("1200.50")),
            ("TOR003", "Caja de tornillos 10x80", Decimal("1500.00")),
        ]

        # 4. El archivo queda guardado, con su nombre, su huella y la fecha, como
        # el más reciente; el anterior deja de serlo.
        import hashlib

        archivo = ArchivoExcel.objects.get(proveedor=perez, nombre_archivo="lista_diciembre.xlsx")
        assert archivo.mas_reciente is True
        assert archivo.hash_sha256 == hashlib.sha256(contenido).hexdigest()
        assert archivo.fecha_subida.isoformat().startswith("2026-11-24")
        anterior.refresh_from_db()
        assert anterior.mas_reciente is False

        # 5. Se anuncia la actualización y le llega al gerente.
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in avisos] == [
            (None, "Actualización de catálogo", True)
        ]
        assert UsuarioNotificacion.objects.filter(
            usuario=gerente, notificacion__operacion="Actualización de catálogo"
        ).exists()
