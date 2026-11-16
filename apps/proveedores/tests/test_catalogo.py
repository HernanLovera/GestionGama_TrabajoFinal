"""
Pruebas de la lectura y el procesamiento del catálogo de precios (CU-27,
RF-08, RF-09, RNF-12) — Gestión Gama.

Pruebas unitarias: la lectura del archivo (`leer_catalogo`, en
apps/proveedores/catalogo.py), el resumen de lo que cambiaría
(`proveedor.resumen_catalogo`), el procesamiento (`proveedor.cargar_catalogo`),
el alta y la modificación con el archivo, la tarea que limpia los temporales y
el tiempo de procesamiento de RNF-12.

Fuentes: CU-27, CU-28, CU-29, CO-32, CO-34, RF-08, RF-09, RNF-12, el modelo
relacional y las decisiones del autor D-825 a D-842.

Los archivos se arman en la prueba y se guardan en una carpeta temporal, no en
media/ (D-840).
"""

import os
import time
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.catalogo import leer_catalogo
from apps.proveedores.models import ArchivoExcel, CatalogoPrecios, Proveedor
from apps.proveedores.tasks import limpiar_temporales
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .catalogos import TRES_PRODUCTOS, archivo, csv, xlsx

pytestmark = pytest.mark.django_db

FORMATO = "El archivo debe ser .xlsx o .csv."
TAMANO = "El archivo supera los 5 MB."
ILEGIBLE = "No se pudo leer el archivo."


# ---------------------------------------------------------------------------- ayudas


def problemas(archivo_catalogo):
    """Los mensajes con los que se rechaza el archivo."""
    with pytest.raises(ValidationError) as rechazo:
        leer_catalogo(archivo_catalogo)
    return rechazo.value.messages


def items(proveedor):
    """El catálogo del proveedor: {código: (nombre, precio)}."""
    catalogo = CatalogoPrecios.objects.filter(proveedor=proveedor).first()
    if catalogo is None:
        return None
    return {
        item.cod_producto: (item.nombre_producto, item.precio_compra)
        for item in catalogo.items.all()
    }


def archivos(proveedor):
    """Los archivos del proveedor: (nombre original, más reciente), por fecha de subida."""
    return list(
        ArchivoExcel.objects.filter(proveedor=proveedor)
        .order_by("fecha_subida", "pk")
        .values_list("nombre_archivo", "mas_reciente")
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def media_temporal(settings, tmp_path):
    """Los archivos que se guardan van a una carpeta temporal de la prueba (D-840)."""
    settings.MEDIA_ROOT = str(tmp_path)
    return tmp_path


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def gerente(db):
    return crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")


@pytest.fixture
def perez(db):
    return Proveedor.crear(
        "Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "Av. San Martín 1234, Salta", ""
    )


@pytest.fixture
def con_catalogo(perez):
    """Pérez, con su primer catálogo cargado el 10/11/2026 a las 9: TOR001, TOR002 y CEM001."""
    with freeze_time("2026-11-10 12:00"):  # 9:00 en Buenos Aires
        perez.cargar_catalogo(xlsx(TRES_PRODUCTOS))
    return perez


# ############################################################################
# 11. LECTURA DEL CATÁLOGO — CU-27 paso 2, RF-08, D-825 a D-829
# ############################################################################


class TestLecturaDelCatalogo:
    def test_lee_un_xlsx(self):
        """[CP-1485] paso 1"""
        assert leer_catalogo(xlsx(TRES_PRODUCTOS)) == [
            ("TOR001", "Caja de tornillos 6x40", Decimal("950.00")),
            ("TOR002", "Caja de tornillos 8x60", Decimal("1200.50")),
            ("CEM001", "Bolsa de cemento 25 kg", Decimal("8200.00")),
        ]

    def test_los_titulos_y_las_columnas(self):
        """[CP-1485] paso 2"""
        archivo_catalogo = xlsx(
            [("Bahco", 950, "  tor001 ", "Caja de tornillos 6x40", 12), (None,) * 5],
            encabezados=(
                "Marca",
                "PRECIO UNITARIO",
                "codigo del producto",
                "Nombre del Producto",
                "Stock",
            ),
        )

        assert leer_catalogo(archivo_catalogo) == [
            ("TOR001", "Caja de tornillos 6x40", Decimal("950.00"))
        ]

    def test_el_nombre_es_opcional(self):
        """[CP-1485] paso 3"""
        assert leer_catalogo(xlsx([("TOR001", None, 950)])) == [("TOR001", "", Decimal("950.00"))]

    def test_el_precio_cero(self):
        """[CP-1485] paso 4"""
        assert leer_catalogo(xlsx([("TOR001", "Muestra", 0)])) == [
            ("TOR001", "Muestra", Decimal("0.00"))
        ]

    def test_un_codigo_numerico(self):
        """[CP-1485] paso 5"""
        assert leer_catalogo(xlsx([(1001, "Caja de tornillos 6x40", 950)])) == [
            ("1001", "Caja de tornillos 6x40", Decimal("950.00"))
        ]

    @pytest.mark.parametrize(
        "texto, codificacion",
        [
            ("Código;Nombre;Precio\nTOR001;Caja de tornillos 6x40;1.234,56\n", "utf-8-sig"),
            ("Codigo,Nombre,Precio\nTOR001,Caja de tornillos 6x40,1234.56\n", "utf-8"),
            ("Código;Nombre;Precio\nTOR001;Caja de tornillos 6x40;1234,56\n", "cp1252"),
        ],
        ids=["punto_y_coma_utf8", "coma_utf8", "punto_y_coma_windows"],
    )
    def test_lee_un_csv(self, texto, codificacion):
        """[CP-1486]"""
        assert leer_catalogo(csv(texto, codificacion=codificacion)) == [
            ("TOR001", "Caja de tornillos 6x40", Decimal("1234.56"))
        ]

    @pytest.mark.parametrize("nombre", ["lista.xls", "lista.docx", "lista.txt", "lista"])
    def test_otro_formato(self, nombre):
        """[CP-1487] paso 1"""
        assert problemas(archivo(b"Codigo;Nombre;Precio\nTOR001;x;1\n", nombre)) == [FORMATO]

    def test_la_extension_sin_distinguir_mayusculas(self):
        """[CP-1487] paso 2"""
        assert len(leer_catalogo(xlsx(TRES_PRODUCTOS, nombre="LISTA.XLSX"))) == 3

    def test_exactamente_5_mb(self):
        """[CP-1488] paso 2"""
        encabezado = "Codigo;Nombre;Precio\n"
        limite = 5 * 1024 * 1024
        cantidad = (limite - len(encabezado)) // 24  # cada fila ocupa 24 bytes
        filas = [f"T{n:07d};{'n' * 10};950\n" for n in range(cantidad - 1)]
        # La última fila completa el tamaño justo, con un nombre más largo.
        falta = limite - len(encabezado) - 24 * (cantidad - 1)
        filas.append(f"U{0:07d};{'n' * (falta - 14)};950\n")
        texto = encabezado + "".join(filas)
        assert len(texto.encode()) == limite

        assert len(leer_catalogo(csv(texto))) == cantidad

    def test_mas_de_5_mb(self):
        """[CP-1488] paso 1"""
        fila = "TOR{:05d};" + "n" * 40 + ";950\n"
        texto = "Codigo;Nombre;Precio\n" + "".join(fila.format(n % 99999) for n in range(110000))
        assert len(texto.encode()) > 5 * 1024 * 1024

        assert problemas(csv(texto)) == [TAMANO]

    @pytest.mark.parametrize(
        "contenido, nombre",
        [
            (b"esto no es un libro de Excel", "lista.xlsx"),
            (b"Codigo;Nombre;Precio\n\x81\x8d;x;1\n", "lista.csv"),
        ],
        ids=["xlsx_danado", "csv_ilegible"],
    )
    def test_un_archivo_que_no_se_puede_leer(self, contenido, nombre):
        """[CP-1489]"""
        assert problemas(archivo(contenido, nombre)) == [ILEGIBLE]

    @pytest.mark.parametrize(
        "encabezados, mensaje",
        [
            (("Producto", "Nombre", "Precio"), "Falta la columna del código."),
            (("Codigo", "Descripción", "Precio"), "Falta la columna del nombre."),
            (("Codigo", "Nombre", "Costo"), "Falta la columna del precio."),
        ],
    )
    def test_falta_una_columna(self, encabezados, mensaje):
        """[CP-1490] pasos 1 a 3"""
        assert problemas(xlsx(TRES_PRODUCTOS, encabezados=encabezados)) == [
            "El catálogo tiene 1 problema:",
            mensaje,
        ]

    def test_faltan_dos_columnas(self):
        """[CP-1490] paso 5"""
        encabezados = ("Codigo", "Descripción", "Costo")

        assert problemas(xlsx(TRES_PRODUCTOS, encabezados=encabezados)) == [
            "El catálogo tiene 2 problemas:",
            "Falta la columna del nombre.",
            "Falta la columna del precio.",
        ]

    def test_sin_productos(self):
        """[CP-1490] paso 4"""
        assert problemas(xlsx([])) == [
            "El catálogo tiene 1 problema:",
            "El catálogo no tiene productos.",
        ]

    def test_los_problemas_de_cada_fila(self):
        """[CP-1491]"""
        filas = [
            ("TOR001", "Bien", 950),  # fila 2
            (None, "Sin código", 950),  # fila 3
            ("T" * 21, "Código largo", 950),  # fila 4
            ("TOR005", "n" * 301, 950),  # fila 5
            ("TOR006", "Sin precio", None),  # fila 6
            ("TOR007", "Precio de texto", "barato"),  # fila 7
            ("TOR008", "Precio negativo", -1),  # fila 8
            ("TOR009", "Tres decimales", 9.999),  # fila 9
            ("TOR010", "Precio máximo", 99999999.99),  # fila 10, bien
            ("TOR011", "Precio de más", 100000000),  # fila 11
            ("TOR012", "Precio lógico", True),  # fila 12
            ("TOR013", "Precio infinito", "inf"),  # fila 13
        ]

        assert problemas(xlsx(filas)) == [
            "El catálogo tiene 10 problemas:",
            "Fila 3: falta el código.",
            "Fila 4: el código no puede superar los 20 caracteres.",
            "Fila 5: el nombre no puede superar los 300 caracteres.",
            "Fila 6: falta el precio.",
            "Fila 7: el precio no es un número.",
            "Fila 8: el precio no puede ser negativo.",
            "Fila 9: el precio tiene más de dos decimales.",
            "Fila 11: el precio no puede superar 99.999.999,99.",
            "Fila 12: el precio no es un número.",
            "Fila 13: el precio no es un número.",
        ]

    def test_un_codigo_con_otros_simbolos(self):
        """[CP-1579]"""
        filas = [
            ("TOR-001", "Con guion", 950),  # fila 2
            ("TOR.002", "Con punto", 950),  # fila 3
            ("TOR 003", "Con un espacio en el medio", 950),  # fila 4
            ("CAÑ001", "Con eñe", 950),  # fila 5
            ("tor004", "En minúsculas: se acepta", 950),  # fila 6
        ]

        mensaje = "el código solo puede tener letras y números, sin espacios ni otros símbolos."
        assert problemas(xlsx(filas)) == [
            "El catálogo tiene 4 problemas:",
            f"Fila 2: {mensaje}",
            f"Fila 3: {mensaje}",
            f"Fila 4: {mensaje}",
            f"Fila 5: {mensaje}",
        ]

    def test_un_codigo_repetido(self):
        """[CP-1492]"""
        filas = [("TOR001", "a", 1), ("CEM001", "b", 2), ("tor001", "c", 3)]

        assert problemas(xlsx(filas)) == [
            "El catálogo tiene 1 problema:",
            "Fila 4: el código TOR001 está repetido (también en la fila 2).",
        ]

    def test_mas_de_diez_problemas(self):
        """[CP-1493]"""
        filas = [(f"TOR{n:03d}", "Sin precio", None) for n in range(23)]

        mensajes = problemas(xlsx(filas))

        assert mensajes[0] == "El catálogo tiene 23 problemas (se muestran los primeros 10):"
        assert mensajes[1:] == [f"Fila {fila}: falta el precio." for fila in range(2, 12)]

    def test_exactamente_diez_problemas(self):
        """[CP-1493] paso 2"""
        filas = [(f"TOR{n:03d}", "Sin precio", None) for n in range(10)]

        mensajes = problemas(xlsx(filas))

        assert mensajes[0] == "El catálogo tiene 10 problemas:"
        assert len(mensajes) == 11


# ############################################################################
# 12. PROCESAMIENTO DEL CATÁLOGO — CU-27 pasos 3 a 5, RF-08, D-830 a D-835
# ############################################################################


class TestProcesamientoDelCatalogo:
    def test_el_primer_catalogo(self, perez, media_temporal):
        """[CP-1494] paso 1"""
        with freeze_time("2026-11-10 12:00"):
            resumen = perez.cargar_catalogo(xlsx(TRES_PRODUCTOS))

        assert items(perez) == {
            "TOR001": ("Caja de tornillos 6x40", Decimal("950.00")),
            "TOR002": ("Caja de tornillos 8x60", Decimal("1200.50")),
            "CEM001": ("Bolsa de cemento 25 kg", Decimal("8200.00")),
        }
        registrado = ArchivoExcel.objects.get()
        assert registrado.proveedor == perez
        assert registrado.nombre_archivo == "lista_perez.xlsx"
        assert registrado.mas_reciente is True
        assert registrado.fecha_subida == timezone.make_aware(datetime(2026, 11, 10, 9))
        assert registrado.archivo.name.startswith("catalogos/")
        assert os.path.exists(os.path.join(media_temporal, registrado.archivo.name))
        assert len(registrado.hash_sha256) == 64
        assert resumen == {
            "total": 3,
            "nuevos": ["CEM001", "TOR001", "TOR002"],
            "cambiados": [],
            "quitados": [],
            "sin_cambios": False,
        }

    def test_un_nombre_de_trescientos_caracteres(self, perez):
        """[CP-1494] paso 2"""
        nombre = "Caja de tornillos " + "n" * 282  # 300 caracteres
        assert len(nombre) == 300

        perez.cargar_catalogo(xlsx([("TOR001", nombre, 950)]))

        assert items(perez) == {"TOR001": (nombre, Decimal("950.00"))}

    def test_un_catalogo_nuevo(self, con_catalogo):
        """[CP-1495]"""
        nuevo = [
            ("TOR001", "Caja de tornillos 6x40", 990),  # cambia el precio
            ("CEM001", "Bolsa de cemento portland 25 kg", 8200),  # cambia solo el nombre
            ("TOR003", "Caja de tornillos 10x80", 1500),  # nuevo
            ("TOR004", "Caja de tornillos 12x100", 1800),  # nuevo
        ]  # TOR002 ya no está

        resumen = con_catalogo.cargar_catalogo(xlsx(nuevo, nombre="lista_diciembre.xlsx"))

        assert items(con_catalogo) == {
            "TOR001": ("Caja de tornillos 6x40", Decimal("990.00")),
            "CEM001": ("Bolsa de cemento portland 25 kg", Decimal("8200.00")),
            "TOR003": ("Caja de tornillos 10x80", Decimal("1500.00")),
            "TOR004": ("Caja de tornillos 12x100", Decimal("1800.00")),
        }
        assert archivos(con_catalogo) == [
            ("lista_perez.xlsx", False),
            ("lista_diciembre.xlsx", True),
        ]
        assert CatalogoPrecios.objects.count() == 1
        assert resumen == {
            "total": 4,
            "nuevos": ["TOR003", "TOR004"],
            "cambiados": ["TOR001"],
            "quitados": ["TOR002"],
            "sin_cambios": False,
        }

    def test_el_mismo_archivo(self, con_catalogo, anuncios):
        """[CP-1496]"""
        antes = items(con_catalogo)

        resumen = con_catalogo.cargar_catalogo(xlsx(TRES_PRODUCTOS, nombre="otra_copia.xlsx"))

        assert resumen["sin_cambios"] is True
        assert items(con_catalogo) == antes
        assert archivos(con_catalogo) == [("lista_perez.xlsx", True)]
        assert anuncios == []

    def test_el_resumen_no_cambia_nada(self, con_catalogo):
        """[CP-1497]"""
        antes = (items(con_catalogo), archivos(con_catalogo))
        filas = leer_catalogo(xlsx([("TOR001", "x", 990), ("TOR009", "y", 10)]))

        resumen = con_catalogo.resumen_catalogo(filas)

        assert resumen == {
            "total": 2,
            "nuevos": ["TOR009"],
            "cambiados": ["TOR001"],
            "quitados": ["CEM001", "TOR002"],
            "sin_cambios": False,
        }
        assert (items(con_catalogo), archivos(con_catalogo)) == antes

    def test_el_anuncio_de_la_actualizacion(self, con_catalogo, gerente, anuncios):
        """[CP-1498] paso 1"""
        nuevo = [
            ("TOR001", "Caja de tornillos 6x40", 990),
            ("CEM001", "Bolsa de cemento 25 kg", 8200),
            ("TOR003", "Caja de tornillos 10x80", 1500),
            ("TOR004", "Caja de tornillos 12x100", 1800),
        ]

        con_catalogo.cargar_catalogo(
            xlsx(nuevo, nombre="lista_diciembre.xlsx"), responsable=gerente
        )

        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Actualización de catálogo",
                "detalle": (
                    "Distribuidora Pérez S.R.L.: 2 nuevos (TOR003, TOR004), 1 con el precio "
                    "cambiado (TOR001), 1 que ya no está (TOR002)"
                ),
                "exito": True,
                "error": None,
            }
        ]

    def test_el_anuncio_en_singular_y_sin_lo_que_no_paso(self, perez, anuncios):
        """[CP-1498] paso 2"""
        perez.cargar_catalogo(xlsx([("TOR001", "Caja", 950)]))

        assert anuncios[0]["usuario"] is None
        assert anuncios[0]["detalle"] == "Distribuidora Pérez S.R.L.: 1 nuevo (TOR001)"

    def test_solo_cambian_nombres(self, con_catalogo, anuncios):
        """[CP-1518]"""
        renombrado = [
            ("TOR001", "Caja de tornillos 6x40", 950),
            ("TOR002", "Caja de tornillos 8x60", 1200.5),
            ("CEM001", "Bolsa de cemento portland 25 kg", 8200),  # cambia solo el nombre
        ]

        resumen = con_catalogo.cargar_catalogo(xlsx(renombrado, nombre="lista_renombrada.xlsx"))

        assert resumen == {
            "total": 3,
            "nuevos": [],
            "cambiados": [],
            "quitados": [],
            "sin_cambios": False,
        }
        assert items(con_catalogo)["CEM001"] == (
            "Bolsa de cemento portland 25 kg",
            Decimal("8200.00"),
        )
        assert archivos(con_catalogo) == [
            ("lista_perez.xlsx", False),
            ("lista_renombrada.xlsx", True),
        ]
        assert [a["detalle"] for a in anuncios] == [
            "Distribuidora Pérez S.R.L.: sin cambios de precios ni de productos"
        ]

    def test_un_archivo_invalido_no_cambia_nada(self, con_catalogo, anuncios):
        """[CP-1499]"""
        antes = (items(con_catalogo), archivos(con_catalogo))

        with pytest.raises(ValidationError):
            con_catalogo.cargar_catalogo(xlsx([("TOR001", "x", None)]))

        assert (items(con_catalogo), archivos(con_catalogo)) == antes
        assert anuncios == []


# ############################################################################
# 13. ALTA Y MODIFICACIÓN CON EL CATÁLOGO — CU-28, CU-29, CO-32, CO-34, D-832
# ############################################################################


class TestAltaYModificacionConElCatalogo:
    def test_alta_con_el_catalogo(self):
        """[CP-1500] paso 1"""
        proveedor = Proveedor.crear(
            "Distribuidora Pérez S.R.L.",
            "ventas@perez.com.ar",
            "",
            "",
            archivo=xlsx(TRES_PRODUCTOS),
        )

        assert set(items(proveedor)) == {"TOR001", "TOR002", "CEM001"}
        assert archivos(proveedor) == [("lista_perez.xlsx", True)]

    def test_alta_con_un_catalogo_invalido(self):
        """[CP-1500] paso 2"""
        with pytest.raises(ValidationError):
            Proveedor.crear(
                "Distribuidora Pérez S.R.L.",
                "ventas@perez.com.ar",
                "",
                "",
                archivo=xlsx([("TOR001", "x", None)]),
            )

        assert not Proveedor.objects.exists()
        assert not CatalogoPrecios.objects.exists()
        assert not ArchivoExcel.objects.exists()

    def test_modificacion_con_el_catalogo(self, con_catalogo):
        """[CP-1500] paso 3"""
        con_catalogo.modificar(
            "Pérez Mayorista", "", "", archivo=xlsx([("TOR009", "Nuevo", 10)], nombre="b.xlsx")
        )

        con_catalogo.refresh_from_db()
        assert con_catalogo.nombre_proveedor == "Pérez Mayorista"
        assert items(con_catalogo) == {"TOR009": ("Nuevo", Decimal("10.00"))}

    def test_modificacion_con_un_catalogo_invalido(self, con_catalogo):
        """[CP-1500] paso 4"""
        antes = items(con_catalogo)

        with pytest.raises(ValidationError):
            con_catalogo.modificar("Pérez Mayorista", "", "", archivo=xlsx([], nombre="b.xlsx"))

        con_catalogo.refresh_from_db()
        assert con_catalogo.nombre_proveedor == "Distribuidora Pérez S.R.L."
        assert items(con_catalogo) == antes


# ############################################################################
# 14. RENDIMIENTO — RNF-12, D-841
# ############################################################################


class TestRendimiento:
    def test_mil_articulos_en_menos_de_un_minuto(self, perez):
        """[CP-1501]"""
        primero = [(f"ART{n:04d}", f"Artículo {n}", 100 + n) for n in range(1000)]
        perez.cargar_catalogo(xlsx(primero, nombre="primero.xlsx"))
        # El segundo: 200 con el precio cambiado, 100 que ya no están y 100 nuevos.
        segundo = [
            (f"ART{n:04d}", f"Artículo {n}", 100 + n + (1 if n < 300 else 0))
            for n in range(100, 1000)
        ] + [(f"NUE{n:04d}", f"Nuevo {n}", 50) for n in range(100)]

        inicio = time.monotonic()
        filas = leer_catalogo(xlsx(segundo, nombre="segundo.xlsx"))
        perez.resumen_catalogo(filas)
        resumen = perez.cargar_catalogo(xlsx(segundo, nombre="segundo.xlsx"))
        demora = time.monotonic() - inicio

        assert demora < 60
        assert len(resumen["cambiados"]) == 200
        assert len(resumen["quitados"]) == 100
        assert len(resumen["nuevos"]) == 100
        assert len(items(perez)) == 1000


# ############################################################################
# 15. LIMPIEZA DE LOS ARCHIVOS TEMPORALES — D-836, D-837
# ############################################################################


class TestLimpiezaDeTemporales:
    def test_borra_los_temporales_de_mas_de_un_dia(self, media_temporal):
        """[CP-1502]"""
        temporales = media_temporal / "temporales"
        temporales.mkdir()
        viejo = temporales / "viejo.xlsx"
        de_ayer = temporales / "de_ayer.xlsx"
        reciente = temporales / "reciente.xlsx"
        catalogos = media_temporal / "catalogos"
        catalogos.mkdir()
        guardado = catalogos / "lista_perez.xlsx"
        for ruta in (viejo, de_ayer, reciente, guardado):
            ruta.write_bytes(b"contenido")
        hace_dos_dias = time.time() - timedelta(days=2).total_seconds()
        hace_20_horas = time.time() - timedelta(hours=20).total_seconds()
        os.utime(viejo, (hace_dos_dias, hace_dos_dias))
        os.utime(de_ayer, (hace_20_horas, hace_20_horas))
        os.utime(guardado, (hace_dos_dias, hace_dos_dias))

        limpiar_temporales()

        assert not viejo.exists()
        assert de_ayer.exists()  # todavía no pasó un día
        assert reciente.exists()
        assert guardado.exists()

    def test_sin_la_carpeta_no_falla(self):
        """[CP-1502] paso 3"""
        limpiar_temporales()

    def test_esta_programada_a_las_cero_horas(self):
        """[CP-1503]"""
        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.proveedores.tasks.limpiar_temporales"
        ]

        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(hour=0, minute=0)
