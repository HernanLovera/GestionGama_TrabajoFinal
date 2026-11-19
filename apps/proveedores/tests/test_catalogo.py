"""
Pruebas de la lectura y el procesamiento del catálogo de precios (CU-27,
RF-08, RF-09, RNF-12) — Gestión Gama.

Pruebas unitarias: la lectura del archivo (`leer_catalogo`, en
apps/proveedores/catalogo.py), el resumen de lo que cambiaría
(`proveedor.resumen_catalogo`), el procesamiento (`proveedor.cargar_catalogo`),
el alta y la modificación con el archivo, la tarea que limpia los temporales y
el tiempo de procesamiento de RNF-12.

Fuentes: CU-27, CU-28, CU-29, CO-32, CO-34, RF-08, RF-09, RNF-12, el modelo
relacional y las decisiones del autor D-825 a D-842. La sección 19, la lectura
con las columnas que eligió el usuario y la muestra de la ventana (D-963). La
sección 20, el nombre obligatorio, la carga que actualiza solo el precio y la
edición manual del catálogo (D-968 a D-970).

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
from apps.proveedores.catalogo import leer_catalogo, muestra_del_catalogo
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
    """El catálogo del proveedor: {código del proveedor: (nombre, precio)}."""
    catalogo = CatalogoPrecios.objects.filter(proveedor=proveedor).first()
    if catalogo is None:
        return None
    return {
        item.cod_prod_prov: (item.nombre_producto, item.precio_compra)
        for item in catalogo.items.all()
    }


def principal(resumen):
    """Lo que el resumen dice del archivo: el total, los nuevos, los cambiados y si no cambia nada."""
    return {clave: resumen[clave] for clave in ("total", "nuevos", "cambiados", "sin_cambios")}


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

        # El código del proveedor, sin los espacios de los extremos y tal como viene (D-952).
        assert leer_catalogo(archivo_catalogo) == [
            ("tor001", "Caja de tornillos 6x40", Decimal("950.00"))
        ]

    def test_una_fila_sin_nombre(self):
        """[CP-1485] paso 3"""
        # El nombre es obligatorio (D-968): antes, la fila se leía con el nombre vacío.
        assert problemas(xlsx([("TOR001", None, 950)])) == [
            "El catálogo tiene 1 problema:",
            "Fila 2: falta el nombre.",
        ]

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
            ("T" * 51, "Código largo", 950),  # fila 4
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
            "Fila 4: el código no puede superar los 50 caracteres.",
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

        # El código es el del proveedor: se acepta tal como viene (D-952).
        assert [codigo for codigo, _, _ in leer_catalogo(xlsx(filas))] == [
            "TOR-001",
            "TOR.002",
            "TOR 003",
            "CAÑ001",
            "tor004",
        ]

    def test_un_codigo_repetido(self):
        """[CP-1492]"""
        filas = [("TOR001", "a", 1), ("CEM001", "b", 2), ("TOR001", "c", 3)]

        # Se lee entero: las repetidas se resuelven al cargarlo (D-952).
        assert [codigo for codigo, _, _ in leer_catalogo(xlsx(filas))] == [
            "TOR001",
            "CEM001",
            "TOR001",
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
        assert principal(resumen) == {
            "total": 3,
            "nuevos": ["CEM001", "TOR001", "TOR002"],
            "cambiados": [],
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
            ("CEM001", "Bolsa de cemento portland 25 kg", 8200),  # el nombre no cambia (D-969)
            ("TOR003", "Caja de tornillos 10x80", 1500),  # nuevo
            ("TOR004", "Caja de tornillos 12x100", 1800),  # nuevo
        ]  # TOR002 no viene: se conserva (D-952)

        resumen = con_catalogo.cargar_catalogo(xlsx(nuevo, nombre="lista_diciembre.xlsx"))

        assert items(con_catalogo) == {
            "TOR001": ("Caja de tornillos 6x40", Decimal("990.00")),
            "CEM001": ("Bolsa de cemento 25 kg", Decimal("8200.00")),
            "TOR003": ("Caja de tornillos 10x80", Decimal("1500.00")),
            "TOR004": ("Caja de tornillos 12x100", Decimal("1800.00")),
            "TOR002": ("Caja de tornillos 8x60", Decimal("1200.50")),
        }
        assert archivos(con_catalogo) == [
            ("lista_perez.xlsx", False),
            ("lista_diciembre.xlsx", True),
        ]
        assert CatalogoPrecios.objects.count() == 1
        assert principal(resumen) == {
            "total": 4,
            "nuevos": ["TOR003", "TOR004"],
            "cambiados": ["TOR001"],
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

        assert principal(resumen) == {
            "total": 2,
            "nuevos": ["TOR009"],
            "cambiados": ["TOR001"],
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
                    "cambiado (TOR001)"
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

        # La carga actualiza solo el precio (D-969): el nombre nuevo no cuenta.
        assert principal(resumen) == {
            "total": 3,
            "nuevos": [],
            "cambiados": [],
            "sin_cambios": True,
        }
        assert items(con_catalogo)["CEM001"] == (
            "Bolsa de cemento 25 kg",
            Decimal("8200.00"),
        )
        assert archivos(con_catalogo) == [("lista_perez.xlsx", True)]
        assert anuncios == []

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
        # TOR009 se agrega; las filas que no vinieron se conservan (D-952).
        assert items(con_catalogo) == {
            "TOR001": ("Caja de tornillos 6x40", Decimal("950.00")),
            "TOR002": ("Caja de tornillos 8x60", Decimal("1200.50")),
            "CEM001": ("Bolsa de cemento 25 kg", Decimal("8200.00")),
            "TOR009": ("Nuevo", Decimal("10.00")),
        }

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
        # El segundo: 200 con el precio cambiado, 100 que no vienen (se conservan) y 100 nuevos.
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
        assert len(resumen["nuevos"]) == 100
        assert len(items(perez)) == 1100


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


# ############################################################################
# 17. EL CÓDIGO DEL PROVEEDOR Y LA COMPARACIÓN POR NOMBRE — D-952
# ############################################################################


OBSERVACIONES = "Catálogo con observaciones"
NINGUNO = "ningún producto activo con ese nombre"
MAS_DE_UNO = "más de un producto activo con ese nombre"
CODIGO_REPETIDO = "el código está repetido con otros datos"
NOMBRE_REPETIDO = "el nombre está repetido en el catálogo recibido"
OTRA_FILA = "otra fila del catálogo tiene el mismo nombre"


def producto(codigo, nombre, baja=False):
    """Un producto empaquetado del inventario, activo o dado de baja."""
    from apps.inventario.models import (
        Categoria,
        FormulaCalculo,
        Marca,
        Modelo,
        ProductoEmpaquetado,
        Tamano,
    )

    FormulaCalculo.obtener_formula()
    creado = ProductoEmpaquetado.crear(
        nombre=nombre,
        cod_producto=codigo,
        marca=Marca.objects.get_or_create(nombre="Bahco")[0],
        modelo=Modelo.objects.get_or_create(nombre="B640")[0],
        categoria=Categoria.objects.get_or_create(nombre="Fijaciones")[0],
        tamano=Tamano.objects.get_or_create(nombre="6x40 mm")[0],
        tipo_medicion="Unidades",
        precio_compra=Decimal("1000.00"),
        es_fraccionable=False,
        es_expirable=False,
        cant_paquete=Decimal("1"),
    )
    if baja:
        creado.dar_baja()
    return creado


@pytest.fixture
def del_inventario(db):
    """
    TOR001 "Caja de tornillos 6x40" y CEM001 "Bolsa de cemento 25 kg", activos;
    TOR002 "Caja de tornillos 8x60", dado de baja; ROD001 y ROD002, los dos
    "Rodillo", activos.
    """
    producto("TOR001", "Caja de tornillos 6x40")
    producto("CEM001", "Bolsa de cemento 25 kg")
    producto("TOR002", "Caja de tornillos 8x60", baja=True)
    producto("ROD001", "Rodillo")
    producto("ROD002", "Rodillo")


def vinculos(proveedor):
    """El catálogo: {código del proveedor: (nombre, precio, código del sistema)}."""
    catalogo = CatalogoPrecios.objects.get(proveedor=proveedor)
    return {
        item.cod_prod_prov: (item.nombre_producto, item.precio_compra, item.cod_producto)
        for item in catalogo.items.all()
    }


def observadas(avisos):
    """Los avisos de las observaciones: (detalle, usuario, solo para el gerente)."""
    return [
        (a["detalle"], a["usuario"], a.get("solo_gerente"))
        for a in avisos
        if a["operacion"] == OBSERVACIONES
    ]


def correos_de_observaciones():
    from django.core import mail

    return [c for c in mail.outbox if c.subject.startswith("Observaciones del catálogo")]


class TestLaLecturaConElCodigoDelProveedor:
    def test_el_codigo_del_archivo_es_el_del_proveedor(self):
        """[CP-1711]"""
        filas = [
            (" LT-01/b ", "Caja de tornillos 6x40", 950),
            ("lt 02", "Bolsa de cemento 25 kg", 8200),
            ("LT-01/b", "Caja de tornillos 6x40", 950),
            ("LT-03", "Caja de tornillos 6x40", 990),
        ]

        assert [codigo for codigo, _, _ in leer_catalogo(xlsx(filas))] == [
            "LT-01/b",
            "lt 02",
            "LT-01/b",
            "LT-03",
        ]
        assert problemas(xlsx([("x" * 51, "Largo", 10)])) == [
            "El catálogo tiene 1 problema:",
            "Fila 2: el código no puede superar los 50 caracteres.",
        ]


class TestLaCargaConElCodigoDelProveedor:
    def test_el_primer_catalogo_y_el_codigo_del_sistema(
        self, perez, gerente, del_inventario, avisos
    ):
        """[CP-1712]"""
        from django.core import mail

        mail.outbox.clear()
        filas = [
            ("LT-01", "caja  de TORNILLOS 6x40", 950),
            ("LT-02", "Bolsa de cemento 25 kg", 8200),
            ("LT-03", "Caja de tornillos 8x60", 700),
            ("LT-04", "Pincel 2 pulgadas", 300),
            ("LT-05", "Rodillo", 450),
        ]

        perez.cargar_catalogo(xlsx(filas, nombre="lista.xlsx"))

        assert {codigo: cod for codigo, (_, _, cod) in vinculos(perez).items()} == {
            "LT-01": "TOR001",
            "LT-02": "CEM001",
            "LT-03": "",
            "LT-04": "",
            "LT-05": "",
        }
        assert [a["operacion"] for a in avisos if a["operacion"] != OBSERVACIONES] == [
            "Actualización de catálogo"
        ]
        [(detalle, usuario, solo_gerente)] = observadas(avisos)
        assert usuario is None and solo_gerente is True
        assert detalle.startswith("Distribuidora Pérez S.R.L. (lista.xlsx): ")
        for codigo, motivo in (("LT-03", NINGUNO), ("LT-04", NINGUNO), ("LT-05", MAS_DE_UNO)):
            assert f'{codigo} "' in detalle and motivo in detalle, codigo
        assert "LT-01" not in detalle and "LT-02" not in detalle
        [correo] = correos_de_observaciones()
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Observaciones del catálogo de Distribuidora Pérez S.R.L."
        assert all(codigo in correo.body for codigo in ("LT-03", "LT-04", "LT-05"))

    def test_un_catalogo_nuevo_se_compara_por_el_codigo_del_proveedor(
        self, perez, del_inventario, avisos
    ):
        """[CP-1713]"""
        perez.cargar_catalogo(
            xlsx(
                [
                    ("LT-01", "Caja de tornillos 6x40", 950),
                    ("LT-02", "Bolsa de cemento 25 kg", 8200),
                    ("LT-04", "Pincel 2 pulgadas", 300),
                ]
            )
        )
        producto("PIN002", "Pincel 2 pulgadas")
        avisos.clear()

        perez.cargar_catalogo(
            xlsx(
                [
                    ("LT-01", "Caja de tornillos 6x40 (caja x100)", 990),
                    ("LT-04", "Pincel 2 pulgadas", 300),
                    ("LT-06", "Bolsa de cal 20 kg", 500),
                ],
                nombre="nuevo.xlsx",
            )
        )

        assert vinculos(perez) == {
            "LT-01": ("Caja de tornillos 6x40", Decimal("990.00"), "TOR001"),
            "LT-02": ("Bolsa de cemento 25 kg", Decimal("8200.00"), "CEM001"),
            "LT-04": ("Pincel 2 pulgadas", Decimal("300.00"), "PIN002"),
            "LT-06": ("Bolsa de cal 20 kg", Decimal("500.00"), ""),
        }
        assert "Actualización de catálogo" in [a["operacion"] for a in avisos]
        [(detalle, _, _)] = observadas(avisos)
        assert 'LT-06 "' in detalle and NINGUNO in detalle
        assert "LT-04" not in detalle

    def test_las_filas_repetidas_en_el_archivo(self, perez, del_inventario, avisos):
        """[CP-1714]"""
        filas = [
            ("LT-01", "Caja de tornillos 6x40", 950),
            ("LT-01", "Caja de tornillos 6x40", 950),
            ("LT-07", "Bolsa de cemento 25 kg", 8200),
            ("LT-07", "Bolsa de cemento 25 kg", 8500),
            ("LT-08", "Caja de tornillos 8x60 x50", 600),
            ("LT-09", "Caja de tornillos 8x60 x50", 650),
        ]

        perez.cargar_catalogo(xlsx(filas))

        assert vinculos(perez) == {
            "LT-01": ("Caja de tornillos 6x40", Decimal("950.00"), "TOR001"),
            "LT-08": ("Caja de tornillos 8x60 x50", Decimal("600.00"), ""),
            "LT-09": ("Caja de tornillos 8x60 x50", Decimal("650.00"), ""),
        }
        [(detalle, _, _)] = observadas(avisos)
        assert 'LT-07 "' in detalle and CODIGO_REPETIDO in detalle
        assert 'LT-08 "' in detalle and 'LT-09 "' in detalle and NOMBRE_REPETIDO in detalle

    def test_un_nombre_que_ya_esta_en_el_catalogo(self, perez, del_inventario, avisos):
        """[CP-1715]"""
        perez.cargar_catalogo(xlsx([("LT-01", "Caja de tornillos 6x40", 950)]))
        avisos.clear()

        # LT-01 no viene: sigue en el catálogo, con su nombre (D-952).
        perez.cargar_catalogo(xlsx([("LT-10", "Caja de tornillos 6x40", 940)], nombre="nuevo.xlsx"))

        assert {codigo: cod for codigo, (_, _, cod) in vinculos(perez).items()} == {
            "LT-01": "TOR001",
            "LT-10": "",
        }
        [(detalle, _, _)] = observadas(avisos)
        assert 'LT-10 "' in detalle and OTRA_FILA in detalle
        assert "LT-01" not in detalle

    def test_un_producto_ya_vinculado_a_otra_fila(self, perez, del_inventario, avisos):
        """[CP-1721]"""
        perez.cargar_catalogo(xlsx([("LT-01", "Caja de tornillos 6x40", 950)]))
        assert vinculos(perez)["LT-01"][2] == "TOR001"

        # El nombre se cambia a mano: un catálogo nuevo ya no lo cambia (D-969).
        CatalogoPrecios.objects.get(proveedor=perez).modificar_filas(
            {"LT-01": ("TOR001", "Caja tornillos 6x40 x100", Decimal("950.00"))},
            {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("950.00"))},
        )
        assert vinculos(perez)["LT-01"] == ("Caja tornillos 6x40 x100", Decimal("950.00"), "TOR001")

        avisos.clear()
        perez.cargar_catalogo(xlsx([("LT-20", "Caja de tornillos 6x40", 940)], nombre="c.xlsx"))

        assert vinculos(perez)["LT-20"] == ("Caja de tornillos 6x40", Decimal("940.00"), "")
        assert vinculos(perez)["LT-01"][2] == "TOR001"
        [(detalle, _, _)] = observadas(avisos)
        assert (
            'LT-20 "Caja de tornillos 6x40": sin código del sistema, otra fila del catálogo ya '
            "está vinculada a ese producto." in detalle
        )

    def test_un_archivo_sin_cambios(self, perez, del_inventario, avisos):
        """[CP-1716]"""
        filas = [("LT-01", "Caja de tornillos 6x40", 950), ("LT-04", "Pincel 2 pulgadas", 300)]
        perez.cargar_catalogo(xlsx(filas, nombre="lista.xlsx"))
        avisos.clear()

        # 1. El mismo contenido: no cambia nada, pero se avisa por LT-04.
        resumen = perez.cargar_catalogo(xlsx(filas, nombre="copia.xlsx"))
        assert resumen["sin_cambios"] is True
        assert archivos(perez) == [("lista.xlsx", True)]
        assert [a["operacion"] for a in avisos] == [OBSERVACIONES]
        assert 'LT-04 "' in observadas(avisos)[0][0]

        # 2. Con PIN002 en el inventario, LT-04 se vincula: es un cambio.
        producto("PIN002", "Pincel 2 pulgadas")
        avisos.clear()
        resumen = perez.cargar_catalogo(xlsx(filas, nombre="copia2.xlsx"))
        assert resumen["sin_cambios"] is False
        assert vinculos(perez)["LT-04"][2] == "PIN002"
        assert archivos(perez)[-1] == ("copia2.xlsx", True)
        assert [a["operacion"] for a in avisos] == ["Actualización de catálogo"]

    def test_el_alta_y_la_modificacion_con_el_catalogo(self, gerente, del_inventario, avisos):
        """[CP-1717]"""
        filas = [("LT-01", "Caja de tornillos 6x40", 950), ("LT-04", "Pincel 2 pulgadas", 300)]

        proveedor = Proveedor.crear(
            "Pinturas del Sur",
            "ventas@pinturas.com",
            "",
            "",
            archivo=xlsx(filas, nombre="alta.xlsx"),
            responsable=gerente,
        )

        assert {c: cod for c, (_, _, cod) in vinculos(proveedor).items()} == {
            "LT-01": "TOR001",
            "LT-04": "",
        }
        [(detalle, usuario, _)] = observadas(avisos)
        assert usuario == gerente and 'LT-04 "' in detalle

        avisos.clear()
        proveedor.modificar(
            "Pinturas del Sur",
            "",
            "",
            archivo=xlsx([("LT-01", "Caja de tornillos 6x40", 990)], nombre="mod.xlsx"),
            responsable=gerente,
        )
        assert vinculos(proveedor)["LT-01"][1] == Decimal("990.00")
        assert "LT-04" in vinculos(proveedor)
        [(detalle, usuario, _)] = observadas(avisos)
        assert usuario == gerente and 'LT-04 "' in detalle


@pytest.mark.django_db(transaction=True)
class TestLaMigracionDelCodigoDelProveedor:
    def test_la_migracion_vacia_los_datos_del_modulo(self):
        """[CP-1719]"""
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor

        antes = [("proveedores", "0005_consulta_erronea_y_cantidad_maxima")]
        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        tornillos = producto("TOR001", "Caja de tornillos 6x40")
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            viejos = ejecutor.loader.project_state(antes).apps
            proveedor = viejos.get_model("proveedores", "Proveedor").objects.create(
                nombre_proveedor="Distribuidora Pérez S.R.L.", correo_proveedor="ventas@perez.com"
            )
            catalogo = viejos.get_model("proveedores", "CatalogoPrecios").objects.create(
                proveedor=proveedor
            )
            viejos.get_model("proveedores", "ItemCatalogoPrecios").objects.create(
                catalogo=catalogo, cod_producto="TOR001", nombre_producto="x", precio_compra=1
            )
            viejos.get_model("proveedores", "ArchivoExcel").objects.create(
                proveedor=proveedor,
                archivo="catalogos/a.xlsx",
                nombre_archivo="a.xlsx",
                hash_sha256="0" * 64,
                fecha_subida=timezone.now(),
                mas_reciente=True,
            )
            creada = timezone.now()
            consulta = viejos.get_model("proveedores", "Consulta").objects.create(
                cod_consulta="CON-00000001",
                es_automatica=True,
                fecha_hora_creacion=creada,
                fecha_hora_expiracion=creada + timedelta(hours=48),
                mensaje="",
                estado="Pendiente",
            )
            respuesta = viejos.get_model("proveedores", "RespuestaProveedor").objects.create(
                proveedor=proveedor,
                consulta=consulta,
                estado="Pendiente",
                codigo_enlace="1" * 64,
                enviado=True,
            )
            viejos.get_model("proveedores", "ItemConsulta").objects.create(
                respuesta=respuesta, producto_id=tornillos.pk, cant_solicitada=1
            )

            MigrationExecutor(connection).migrate(despues)

            from apps.proveedores.models import (
                ArchivoExcel as Archivo,
                CatalogoPrecios as Catalogo,
                Consulta,
                ItemCatalogoPrecios as Item,
                ItemConsulta,
                Proveedor as ProveedorNuevo,
                RespuestaProveedor,
            )

            for modelo in (
                ItemConsulta,
                RespuestaProveedor,
                Consulta,
                Item,
                Archivo,
                Catalogo,
                ProveedorNuevo,
            ):
                assert not modelo.objects.exists(), modelo.__name__
            from apps.inventario.models import Producto

            assert Producto.objects.filter(cod_producto="TOR001").exists()
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 19. ELEGIR LAS COLUMNAS DEL CATÁLOGO — CU-27 paso 2 y excepción 2, D-963
# ############################################################################

# El archivo de ejemplo: las columnas de la imagen del autor (Cód. proveedor no
# es un título que el sistema reconozca; Nombre y Precio, sí) y artículos del
# catálogo de ferretería, con los códigos del proveedor.
TITULOS_DE_EJEMPLO = ("Marca", "Nombre", "Cód. proveedor", None, "Precio")
DE_FERRETERIA = [
    ("Bahco", "Destornillador Phillips Mango ergonómico PH3", "BH-2025", None, 3450),
    ("Stanley", "Destornillador Phillips Aislado 1000V PH1", "ST-1027", None, 4110),
    ("Bahco", "Llave combinada Acabado espejo 10mm", "BH-4072", None, 4410),
]
DOS_MAS = [
    ("Bremen", "Destornillador Phillips Mango ergonómico PH0", "BR-2026", None, 3500),
    ("Bahco", "Llave combinada Acabado espejo 17mm", "BH-4073", None, 5750),
]
ELEGIDAS = {"codigo": 3, "nombre": 2, "precio": 5}
LEIDOS = [
    ("BH-2025", "Destornillador Phillips Mango ergonómico PH3", Decimal("3450.00")),
    ("ST-1027", "Destornillador Phillips Aislado 1000V PH1", Decimal("4110.00")),
    ("BH-4072", "Llave combinada Acabado espejo 10mm", Decimal("4410.00")),
]


def csv_de(filas, titulos=TITULOS_DE_EJEMPLO):
    """El mismo catálogo como .csv, separado por punto y coma (D-826)."""
    lineas = [
        ";".join("" if valor is None else str(valor) for valor in fila)
        for fila in [titulos, *filas]
    ]
    return csv("\n".join(lineas))


class TestLasColumnasElegidas:
    def test_un_xlsx_con_las_columnas_elegidas(self):
        """[CP-1751] paso 1"""
        archivo_catalogo = xlsx(DE_FERRETERIA, encabezados=TITULOS_DE_EJEMPLO)

        assert leer_catalogo(archivo_catalogo, columnas=ELEGIDAS) == LEIDOS

    def test_un_csv_con_las_columnas_elegidas(self):
        """[CP-1751] paso 2"""
        assert leer_catalogo(csv_de(DE_FERRETERIA), columnas=ELEGIDAS) == LEIDOS

    def test_las_columnas_elegidas_mandan_sobre_los_titulos(self):
        """[CP-1751] paso 3"""
        archivo_catalogo = xlsx([("TOR001", "Caja de tornillos 6x40", 950)])

        assert leer_catalogo(
            archivo_catalogo, columnas={"codigo": 2, "nombre": 1, "precio": 3}
        ) == [("Caja de tornillos 6x40", "TOR001", Decimal("950.00"))]

    def test_los_problemas_de_las_filas(self):
        """[CP-1752]"""
        con_problema = [
            DE_FERRETERIA[0],
            (None, None, None, None, None),
            ("Stanley", "Destornillador Phillips Aislado 1000V PH1", "ST-1027", None, -5),
            DE_FERRETERIA[2],
        ]
        archivo_catalogo = xlsx(con_problema, encabezados=TITULOS_DE_EJEMPLO)

        with pytest.raises(ValidationError) as rechazo:
            leer_catalogo(archivo_catalogo, columnas=ELEGIDAS)

        assert rechazo.value.messages == [
            "El catálogo tiene 1 problema:",
            "Fila 4: el precio no puede ser negativo.",
        ]


class TestLaMuestraDelCatalogo:
    def test_la_muestra_del_archivo_de_ejemplo(self):
        """[CP-1753] paso 1"""
        titulos, filas, encontradas = muestra_del_catalogo(
            xlsx(DE_FERRETERIA, encabezados=TITULOS_DE_EJEMPLO)
        )

        assert titulos == ["Marca", "Nombre", "Cód. proveedor", "", "Precio"]
        assert filas == [
            ["Bahco", "Destornillador Phillips Mango ergonómico PH3", "BH-2025", "", "3450"],
            ["Stanley", "Destornillador Phillips Aislado 1000V PH1", "ST-1027", "", "4110"],
            ["Bahco", "Llave combinada Acabado espejo 10mm", "BH-4072", "", "4410"],
        ]
        assert encontradas == {"nombre": 2, "precio": 5}

    def test_solo_las_tres_primeras_filas(self):
        """[CP-1753] paso 2"""
        _, filas, _ = muestra_del_catalogo(
            xlsx(DE_FERRETERIA + DOS_MAS, encabezados=TITULOS_DE_EJEMPLO)
        )

        assert [fila[2] for fila in filas] == ["BH-2025", "ST-1027", "BH-4072"]

    def test_titulos_que_no_se_reconocen(self):
        """[CP-1753] paso 3"""
        titulos, _, encontradas = muestra_del_catalogo(
            xlsx(
                [("TOR001", "Caja de tornillos 6x40", 950)],
                encabezados=("Artículo", "Detalle", "Valor"),
            )
        )

        assert titulos == ["Artículo", "Detalle", "Valor"]
        assert encontradas == {}


# ############################################################################
# 20. EL NOMBRE OBLIGATORIO, LA CARGA DEL PRECIO Y LA EDICIÓN MANUAL — CU-27,
#     CU-36, RF-08, D-968 a D-970
# ############################################################################

CAMBIO = "El catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar."
NO_EXISTE = "El código no existe en el inventario."
OTRA_FILA_CON_EL_CODIGO = "Otra fila del catálogo ya tiene ese código."
SIN_NOMBRE = "El nombre es obligatorio."
MANUAL = "Modificación manual de catálogo"
FILAS_LT = [
    ("LT-01", "Caja de tornillos 6x40", 950),
    ("LT-02", "Bolsa de cemento 25 kg", 8200),
    ("LT-04", "Pincel 2 pulgadas", 300),
]


def fraccionable(codigo, nombre, cod_fraccionable):
    """Un producto empaquetado activo que se fracciona en otro código."""
    from apps.inventario.models import (
        Categoria,
        FormulaCalculo,
        Marca,
        Modelo,
        ProductoEmpaquetado,
        Tamano,
    )

    FormulaCalculo.obtener_formula()
    return ProductoEmpaquetado.crear(
        nombre=nombre,
        cod_producto=codigo,
        marca=Marca.objects.get_or_create(nombre="Bahco")[0],
        modelo=Modelo.objects.get_or_create(nombre="B640")[0],
        categoria=Categoria.objects.get_or_create(nombre="Fijaciones")[0],
        tamano=Tamano.objects.get_or_create(nombre="6x40 mm")[0],
        tipo_medicion="Unidades",
        precio_compra=Decimal("1000.00"),
        es_fraccionable=True,
        cod_fraccionable=cod_fraccionable,
        es_expirable=False,
        cant_paquete=Decimal("100"),
    )


@pytest.fixture
def inventario_manual(db):
    """
    TOR001, TOR002, CEM001 y PIN002 "Pincel de cerda 2 pulgadas", empaquetados
    activos; CLV001, que se fracciona en CLV001F; TOR009, dado de baja.
    """
    producto("TOR001", "Caja de tornillos 6x40")
    producto("TOR002", "Caja de tornillos 8x60")
    producto("CEM001", "Bolsa de cemento 25 kg")
    producto("PIN002", "Pincel de cerda 2 pulgadas")
    fraccionable("CLV001", "Caja de clavos 2 pulgadas", "CLV001F")
    producto("TOR009", "Caja de tornillos 4x30", baja=True)


@pytest.fixture
def con_filas_lt(perez, inventario_manual):
    """
    Pérez con LT-01 (TOR001), LT-02 (CEM001) y LT-04 (Pincel 2 pulgadas, sin
    código del sistema), cargado de lista_perez.xlsx el 10/11/2026 a las 9.
    """
    with freeze_time("2026-11-10 12:00"):
        perez.cargar_catalogo(xlsx(FILAS_LT))
    return perez


def actuales(proveedor):
    """El catálogo como lo muestra la pantalla: {código del proveedor: (código, nombre, precio)}."""
    return {
        cod: (codigo, nombre, precio)
        for cod, (nombre, precio, codigo) in vinculos(proveedor).items()
    }


def modificar(proveedor, cambios, mostrados=None, responsable=None):
    """Modifica a mano el catálogo; lo mostrado es, si no se indica, lo de la base."""
    if mostrados is None:
        mostrados = {cod: actuales(proveedor)[cod] for cod in cambios}
    catalogo = CatalogoPrecios.objects.get(proveedor=proveedor)
    return catalogo.modificar_filas(cambios, mostrados, responsable)


def errores_de(rechazo):
    """Los errores del rechazo, por código del proveedor ("__all__" los generales)."""
    if hasattr(rechazo, "error_dict"):
        return rechazo.message_dict
    return {"__all__": rechazo.messages}


class TestElNombreObligatorio:
    def test_una_fila_sin_nombre_rechaza_el_catalogo(self):
        """[CP-1769]"""
        archivo_catalogo = xlsx(
            [
                ("TOR001", "Caja de tornillos 6x40", 950),
                ("TOR002", None, 1200),
                ("CEM001", "   ", 8200),
            ]
        )

        assert problemas(archivo_catalogo) == [
            "El catálogo tiene 2 problemas:",
            "Fila 3: falta el nombre.",
            "Fila 4: falta el nombre.",
        ]

    def test_la_migracion_pone_sin_nombre(self):
        """[CP-1771]"""
        from django.db import IntegrityError, connection, transaction
        from django.db.migrations.executor import MigrationExecutor

        antes = [("proveedores", "0006_codigo_del_proveedor")]
        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            viejos = ejecutor.loader.project_state(antes).apps
            proveedor = viejos.get_model("proveedores", "Proveedor").objects.create(
                nombre_proveedor="Distribuidora Pérez S.R.L.", correo_proveedor="ventas@perez.com"
            )
            catalogo = viejos.get_model("proveedores", "CatalogoPrecios").objects.create(
                proveedor=proveedor
            )
            item_viejo = viejos.get_model("proveedores", "ItemCatalogoPrecios")
            item_viejo.objects.create(
                catalogo=catalogo, cod_prod_prov="LT-01", nombre_producto="", precio_compra=950
            )
            item_viejo.objects.create(
                catalogo=catalogo,
                cod_prod_prov="LT-02",
                nombre_producto="Bolsa de cemento 25 kg",
                precio_compra=8200,
            )

            MigrationExecutor(connection).migrate(despues)

            from apps.proveedores.models import ItemCatalogoPrecios as Item

            assert dict(Item.objects.values_list("cod_prod_prov", "nombre_producto")) == {
                "LT-01": "Sin nombre",
                "LT-02": "Bolsa de cemento 25 kg",
            }
            with pytest.raises(IntegrityError), transaction.atomic():
                Item.objects.filter(cod_prod_prov="LT-02").update(nombre_producto="")
        finally:
            MigrationExecutor(connection).migrate(despues)


class TestLaCargaActualizaSoloElPrecio:
    def test_un_catalogo_nuevo_actualiza_solo_el_precio(self, con_filas_lt, avisos, anuncios):
        """[CP-1772]"""
        avisos.clear()
        nuevo = xlsx(
            [
                ("LT-01", "Caja de tornillos 6x40 x100", 990),
                ("LT-02", "Bolsa de cemento portland 25 kg", 8200),
            ],
            nombre="nuevo.xlsx",
        )

        resumen = con_filas_lt.cargar_catalogo(nuevo)

        assert vinculos(con_filas_lt) == {
            "LT-01": ("Caja de tornillos 6x40", Decimal("990.00"), "TOR001"),
            "LT-02": ("Bolsa de cemento 25 kg", Decimal("8200.00"), "CEM001"),
            "LT-04": ("Pincel 2 pulgadas", Decimal("300.00"), ""),
        }
        assert resumen["cambiados"] == ["LT-01"]
        assert [a["detalle"] for a in anuncios] == [
            "Distribuidora Pérez S.R.L.: 1 con el precio cambiado (LT-01)"
        ]

    def test_se_vincula_con_el_nombre_guardado(self, con_filas_lt, avisos):
        """[CP-1773]"""
        avisos.clear()

        con_filas_lt.cargar_catalogo(
            xlsx([("LT-04", "Pincel de cerda 2 pulgadas", 320)], nombre="nuevo.xlsx")
        )

        assert vinculos(con_filas_lt)["LT-04"] == ("Pincel 2 pulgadas", Decimal("320.00"), "")
        [(detalle, _, _)] = observadas(avisos)
        assert 'LT-04 "Pincel 2 pulgadas"' in detalle and NINGUNO in detalle


class TestModificarElCatalogoAMano:
    def test_modificar_dos_filas(self, con_filas_lt, gerente, avisos, anuncios):
        """[CP-1774]"""
        avisos.clear()
        archivos_antes = archivos(con_filas_lt)

        modificar(
            con_filas_lt,
            {
                "LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("990.00")),
                "LT-04": ("PIN002", "Pincel de cerda 2 pulgadas", Decimal("320.00")),
            },
            responsable=gerente,
        )

        assert vinculos(con_filas_lt) == {
            "LT-01": ("Caja de tornillos 6x40", Decimal("990.00"), "TOR001"),
            "LT-02": ("Bolsa de cemento 25 kg", Decimal("8200.00"), "CEM001"),
            "LT-04": ("Pincel de cerda 2 pulgadas", Decimal("320.00"), "PIN002"),
        }
        assert archivos(con_filas_lt) == archivos_antes
        assert [(a["operacion"], a["detalle"], a["usuario"], a["exito"]) for a in anuncios] == [
            (MANUAL, "Distribuidora Pérez S.R.L.: 2 filas (LT-01, LT-04)", gerente, True)
        ]

    def test_el_codigo_en_minusculas_y_con_espacios(self, con_filas_lt):
        """[CP-1775] paso 1"""
        modificar(con_filas_lt, {"LT-04": ("  pin002 ", "Pincel 2 pulgadas", Decimal("300.00"))})

        assert vinculos(con_filas_lt)["LT-04"][2] == "PIN002"

    def test_quitar_el_codigo_del_sistema(self, con_filas_lt, avisos, anuncios):
        """[CP-1775] paso 2"""
        avisos.clear()
        modificar(con_filas_lt, {"LT-01": ("", "Caja de tornillos 6x40", Decimal("950.00"))})

        assert vinculos(con_filas_lt)["LT-01"][2] == ""
        assert [a["detalle"] for a in anuncios] == ["Distribuidora Pérez S.R.L.: 1 fila (LT-01)"]

    def test_intercambiar_los_codigos_de_dos_filas(self, con_filas_lt):
        """[CP-1775] paso 3"""
        modificar(
            con_filas_lt,
            {
                "LT-01": ("CEM001", "Caja de tornillos 6x40", Decimal("950.00")),
                "LT-02": ("TOR001", "Bolsa de cemento 25 kg", Decimal("8200.00")),
            },
        )

        assert vinculos(con_filas_lt)["LT-01"][2] == "CEM001"
        assert vinculos(con_filas_lt)["LT-02"][2] == "TOR001"

    @pytest.mark.parametrize(
        "nuevo, mensaje",
        [
            (("ZZZ999", "Pincel 2 pulgadas", Decimal("300.00")), NO_EXISTE),
            (("CLV001F", "Pincel 2 pulgadas", Decimal("300.00")), NO_EXISTE),
            (("TOR009", "Pincel 2 pulgadas", Decimal("300.00")), NO_EXISTE),
            (("TOR001", "Pincel 2 pulgadas", Decimal("300.00")), OTRA_FILA_CON_EL_CODIGO),
            (("", "", Decimal("300.00")), SIN_NOMBRE),
            (("", "n" * 301, Decimal("300.00")), "El nombre no puede superar los 300 caracteres."),
            (("", "Pincel 2 pulgadas", None), "Ingrese el precio de compra."),
            (
                ("", "Pincel 2 pulgadas", Decimal("-1.00")),
                "El precio de compra no puede ser negativo.",
            ),
            (
                ("", "Pincel 2 pulgadas", Decimal("10.555")),
                "El precio de compra admite hasta dos decimales.",
            ),
            (
                ("", "Pincel 2 pulgadas", Decimal("100000000.00")),
                "El precio de compra no puede superar 99.999.999,99.",
            ),
        ],
        ids=[
            "codigo_inexistente",
            "codigo_de_un_fraccionado",
            "codigo_dado_de_baja",
            "codigo_de_otra_fila",
            "nombre_vacio",
            "nombre_largo",
            "sin_precio",
            "precio_negativo",
            "tres_decimales",
            "precio_mayor_al_maximo",
        ],
    )
    def test_los_datos_que_no_se_aceptan(self, con_filas_lt, avisos, anuncios, nuevo, mensaje):
        """[CP-1776]"""
        avisos.clear()
        antes = vinculos(con_filas_lt)

        with pytest.raises(ValidationError) as rechazo:
            modificar(con_filas_lt, {"LT-04": nuevo})

        assert errores_de(rechazo.value) == {"LT-04": [mensaje]}
        assert vinculos(con_filas_lt) == antes
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, mostrados",
        [
            (
                {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("990.00"))},
                {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("900.00"))},
            ),
            (
                {"LT-99": ("", "Martillo carpintero 16 oz", Decimal("9800.00"))},
                {"LT-99": ("", "Martillo carpintero 16 oz", Decimal("9500.00"))},
            ),
        ],
        ids=["lo_mostrado_ya_no_es_lo_actual", "una_fila_que_no_es_del_catalogo"],
    )
    def test_el_catalogo_cambio(self, con_filas_lt, cambios, mostrados):
        """[CP-1777]"""
        antes = vinculos(con_filas_lt)

        with pytest.raises(ValidationError) as rechazo:
            modificar(con_filas_lt, cambios, mostrados)

        assert errores_de(rechazo.value) == {"__all__": [CAMBIO]}
        assert vinculos(con_filas_lt) == antes

    def test_sin_cambios(self, con_filas_lt, avisos, anuncios):
        """[CP-1778]"""
        avisos.clear()

        with pytest.raises(ValidationError) as rechazo:
            modificar(con_filas_lt, {"LT-01": actuales(con_filas_lt)["LT-01"]})

        assert errores_de(rechazo.value) == {"__all__": ["No se modificó ninguna fila."]}
        assert anuncios == []

    def test_un_proveedor_dado_de_baja(self, con_filas_lt):
        """[CP-1779]"""
        antes = vinculos(con_filas_lt)
        Proveedor.objects.filter(pk=con_filas_lt.pk).update(baja=True)

        with pytest.raises(ValidationError) as rechazo:
            modificar(
                con_filas_lt, {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("990.00"))}
            )

        assert errores_de(rechazo.value) == {"__all__": ["El proveedor ya está dado de baja."]}
        assert vinculos(con_filas_lt) == antes

    def test_lo_modificado_a_mano_y_un_catalogo_nuevo(self, con_filas_lt):
        """[CP-1781]"""
        modificar(
            con_filas_lt, {"LT-04": ("PIN002", "Pincel de cerda 2 pulgadas", Decimal("320.00"))}
        )

        con_filas_lt.cargar_catalogo(
            xlsx([("LT-04", "Pincel 2 pulgadas", 350)], nombre="nuevo.xlsx")
        )

        assert vinculos(con_filas_lt)["LT-04"] == (
            "Pincel de cerda 2 pulgadas",
            Decimal("350.00"),
            "PIN002",
        )


@pytest.mark.django_db(transaction=True)
class TestModificacionesSimultaneas:
    def test_dos_modificaciones_del_mismo_catalogo(self, con_filas_lt):
        """[CP-1780]"""
        from django.db import transaction

        from .test_models import en_otra_conexion

        mostrado = {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("950.00"))}
        with transaction.atomic():
            modificar(
                con_filas_lt,
                {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("990.00"))},
                mostrado,
            )
            hilo, salida = en_otra_conexion(
                lambda: modificar(
                    Proveedor.objects.get(pk=con_filas_lt.pk),
                    {"LT-01": ("TOR001", "Caja de tornillos 6x40", Decimal("1000.00"))},
                    mostrado,
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [CAMBIO]
        assert vinculos(con_filas_lt)["LT-01"][1] == Decimal("990.00")
