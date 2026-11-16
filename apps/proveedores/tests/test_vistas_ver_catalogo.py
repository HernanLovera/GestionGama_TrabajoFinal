"""
Pruebas de ver y descargar el catálogo de un proveedor (CU-36, RF-10) —
Gestión Gama.

Pruebas de integración: cada una usa la pantalla con el cliente de pruebas de
Django, como lo haría el navegador (el botón "Ver catálogo" de la tabla abre
una ventana; "Descargar" baja el archivo), y verifica lo que recibe el usuario.

Fuentes: CU-36, CO-42 y su DSD, RF-10, RNF-12 y las decisiones del autor D-860
a D-867.

Los permisos no se simulan: el empleado tiene el permiso de ver los
proveedores (D-806); "cajero" representa un rol sin ese permiso. Los catálogos
se cargan con las operaciones del modelo, y los archivos van a una carpeta
temporal, no a media/.
"""

import html
import re
import time

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import ArchivoExcel, Proveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .catalogos import TRES_PRODUCTOS, xlsx

URL = "proveedores:proveedores"
URL_VER = "proveedores:ver_catalogo"
URL_DESCARGAR = "proveedores:descargar_catalogo"


# ---------------------------------------------------------------------------- ayudas


def ver(cliente, proveedor_pk):
    """El botón "Ver catálogo": la ventana, pedida por HTMX."""
    return cliente.get(reverse(URL_VER, args=[proveedor_pk]), HTTP_HX_REQUEST="true")


def descargar(cliente, proveedor_pk):
    """El botón "Descargar": un enlace común, sin HTMX."""
    return cliente.get(reverse(URL_DESCARGAR, args=[proveedor_pk]))


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def filas(respuesta):
    """Las filas de la tabla del catálogo, como listas con el texto de cada celda."""
    contenido = pagina(respuesta)
    cuerpo = re.search(r"<tbody\b.*?</tbody>", contenido, re.S)
    if not cuerpo:
        return []
    return [
        [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", celda))).strip()
            for celda in re.findall(r"<td\b.*?</td>", fila, re.S)
        ]
        for fila in re.findall(r"<tr\b.*?</tr>", cuerpo.group(0), re.S)
    ]


def contenido_descargado(respuesta):
    return b"".join(respuesta.streaming_content)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = str(tmp_path)
    return tmp_path


@pytest.fixture
def cliente(client, db):
    """Una sesión del empleado: tiene el permiso de ver los proveedores."""
    client.force_login(
        crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
    )
    return client


@pytest.fixture
def cliente_sin_permiso(db):
    otro = Client()
    otro.force_login(
        crear_usuario(
            roles=[rol_sin_permiso("proveedores.ver_proveedores")],
            correo_usuario="cajero@gama.com",
        )
    )
    return otro


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def perez(db):
    """Pérez, con su catálogo lista_perez.xlsx subido el 10/11/2026 a las 9."""
    proveedor = Proveedor.crear(
        "Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "Av. San Martín 1234, Salta", ""
    )
    with freeze_time("2026-11-10 12:00"):  # 9:00 en Buenos Aires
        proveedor.cargar_catalogo(xlsx(TRES_PRODUCTOS))
    return proveedor


@pytest.fixture
def lopez(db):
    """López, sin catálogo."""
    return Proveedor.crear("López Herramientas", "contacto@lopez.com", "", "")


# ############################################################################
# 14. VER Y DESCARGAR EL CATÁLOGO — CU-36, CO-42, RF-10, D-860 a D-867
# ############################################################################


class TestLaVentanaDelCatalogo:
    def test_la_ventana_con_el_catalogo(self, cliente, perez, anuncios):
        """[CP-1537]"""
        respuesta = ver(cliente, perez.pk)

        visible = texto(respuesta)
        assert "distribuidora pérez s.r.l." in visible
        assert "catálogo: lista_perez.xlsx, subido el 10/11/2026 a las 09:00" in visible
        assert "3 productos" in visible
        assert filas(respuesta) == [
            ["cem001", "bolsa de cemento 25 kg", "$ 8.200,00"],
            ["tor001", "caja de tornillos 6x40", "$ 950,00"],
            ["tor002", "caja de tornillos 8x60", "$ 1.200,50"],
        ]
        contenido = pagina(respuesta)
        assert f'href="{reverse(URL_DESCARGAR, args=[perez.pk])}"' in contenido
        assert re.search(r"<a\b[^>]*>\s*descargar\s*</a>", contenido)
        assert re.search(r"<button\b[^>]*>\s*cerrar\s*</button>", contenido)
        assert anuncios == []

    def test_un_producto_y_sin_nombre(self, cliente, lopez):
        """[CP-1538]"""
        lopez.cargar_catalogo(xlsx([("TOR001", None, 950)], nombre="lopez.xlsx"))

        respuesta = ver(cliente, lopez.pk)

        assert "1 producto " in texto(respuesta)
        assert "1 productos" not in texto(respuesta)
        assert filas(respuesta) == [["tor001", "—", "$ 950,00"]]

    def test_se_muestra_el_catalogo_mas_reciente(self, cliente, perez):
        """[CP-1539]"""
        # TOR001 sigue; ABC001 es nuevo: se guarda después, pero va primero por su código.
        nuevo = [("TOR001", "Caja de tornillos 6x40", 950), ("ABC001", "Abrazadera", 10)]
        with freeze_time("2026-11-12 15:30"):  # 12:30 en Buenos Aires
            perez.cargar_catalogo(xlsx(nuevo, nombre="lista_nueva.xlsx"))

        respuesta = ver(cliente, perez.pk)

        assert "catálogo: lista_nueva.xlsx, subido el 12/11/2026 a las 12:30" in texto(respuesta)
        assert filas(respuesta) == [
            ["abc001", "abrazadera", "$ 10,00"],
            ["tor001", "caja de tornillos 6x40", "$ 950,00"],
        ]

    def test_un_proveedor_sin_catalogo(self, cliente, lopez):
        """[CP-1540]"""
        respuesta = ver(cliente, lopez.pk)

        visible = texto(respuesta)
        assert "lópez herramientas" in visible
        assert "el proveedor todavía no tiene un catálogo." in visible
        assert filas(respuesta) == []
        assert "descargar" not in visible
        assert re.search(r"<button\b[^>]*>\s*cerrar\s*</button>", pagina(respuesta))

    def test_un_proveedor_dado_de_baja(self, cliente, perez):
        """[CP-1541]"""
        perez.dar_baja()

        assert len(filas(ver(cliente, perez.pk))) == 3
        respuesta = descargar(cliente, perez.pk)
        assert respuesta.status_code == 200
        assert "attachment" in respuesta["Content-Disposition"]

    def test_mil_productos_en_menos_de_5_segundos(self, cliente, lopez):
        """[CP-1542]"""
        mil = [(f"P{n:05d}", f"Producto {n}", n + 0.5) for n in range(1000)]
        lopez.cargar_catalogo(xlsx(mil, nombre="mil.xlsx"))

        inicio = time.perf_counter()
        respuesta = ver(cliente, lopez.pk)
        duracion = time.perf_counter() - inicio

        assert "1000 productos" in texto(respuesta).replace(".", "")
        assert len(filas(respuesta)) == 1000
        assert duracion < 5


class TestLaDescarga:
    def test_descarga_el_archivo_mas_reciente(self, cliente, perez, anuncios):
        """[CP-1543]"""
        respuesta = descargar(cliente, perez.pk)

        assert respuesta.status_code == 200
        assert respuesta["Content-Disposition"].startswith("attachment")
        assert 'filename="lista_perez.xlsx"' in respuesta["Content-Disposition"]
        guardado = ArchivoExcel.objects.get(proveedor=perez)
        assert contenido_descargado(respuesta) == guardado.archivo.read()

        assert anuncios == []

        nuevo = xlsx([("TOR009", "Caja", 10)], nombre="lista_nueva.xlsx")
        perez.cargar_catalogo(nuevo)
        anuncios.clear()  # el anuncio de la carga, que no es de la descarga
        respuesta = descargar(cliente, perez.pk)
        assert 'filename="lista_nueva.xlsx"' in respuesta["Content-Disposition"]
        nuevo.seek(0)
        assert contenido_descargado(respuesta) == nuevo.read()
        assert anuncios == []

    def test_se_descarga_con_el_nombre_original(self, cliente, perez):
        """[CP-1543] paso 3"""
        # Otro archivo con el mismo nombre: se guarda con otro nombre para no pisar
        # el anterior, pero se descarga con el que mandó el proveedor.
        otro = xlsx([("TOR009", "Caja", 10)], nombre="lista_perez.xlsx")
        perez.cargar_catalogo(otro)

        respuesta = descargar(cliente, perez.pk)

        assert 'filename="lista_perez.xlsx"' in respuesta["Content-Disposition"]
        otro.seek(0)
        assert contenido_descargado(respuesta) == otro.read()

    def test_el_archivo_ya_no_esta_en_el_disco(self, cliente, perez):
        """[CP-1544]"""
        guardado = ArchivoExcel.objects.get(proveedor=perez)
        guardado.archivo.storage.delete(guardado.archivo.name)

        assert descargar(cliente, perez.pk).status_code == 404

    def test_un_proveedor_sin_catalogo_no_tiene_descarga(self, cliente, perez, lopez):
        """[CP-1544] paso 2"""
        # Pérez tiene su catálogo: la descarga de López no puede entregar el de otro.
        assert descargar(cliente, lopez.pk).status_code == 404


class TestElAccesoAlCatalogo:
    def test_un_proveedor_que_no_existe(self, cliente, db):
        """[CP-1545]"""
        assert "el proveedor no existe." in texto(ver(cliente, 999999))
        assert descargar(cliente, 999999).status_code == 404

    def test_sin_el_permiso(self, cliente_sin_permiso, perez):
        """[CP-1546]"""
        assert "no tiene acceso a los proveedores." in texto(ver(cliente_sin_permiso, perez.pk))
        respuesta = descargar(cliente_sin_permiso, perez.pk)
        assert "Content-Disposition" not in respuesta
        assert "no tiene acceso" in texto(respuesta)

    def test_sin_sesion(self, client, perez):
        """[CP-1546] paso 3"""
        for respuesta in (ver(client, perez.pk), descargar(client, perez.pk)):
            assert respuesta.url.startswith(reverse("usuarios:login"))


class TestElBotonDeLaTabla:
    def test_ver_catalogo_abre_la_ventana(self, cliente, perez):
        """[CP-1547]"""
        contenido = pagina(cliente.get(reverse(URL)))

        boton = re.search(
            r"<button\b[^>]*hx-get=\"" + re.escape(reverse(URL_VER, args=[perez.pk])) + r"\"[^>]*>",
            contenido,
        )
        assert boton, "el botón Ver catálogo no abre la ventana"
        assert 'hx-target="#modal-contenedor"' in boton.group(0)
        assert 'hx-push-url="false"' in boton.group(0)
