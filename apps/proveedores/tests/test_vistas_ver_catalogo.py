"""
Pruebas de ver y descargar el catálogo de un proveedor (CU-36, RF-10) —
Gestión Gama.

Pruebas de integración: cada una usa la pantalla con el cliente de pruebas de
Django, como lo haría el navegador (el botón "Ver catálogo" de la tabla abre
una ventana; "Descargar" baja el archivo), y verifica lo que recibe el usuario.

Fuentes: CU-36, CO-42 y su DSD, RF-10, RNF-12 y las decisiones del autor D-860
a D-867. Las secciones 41 a 46, la edición manual del catálogo (D-970 a D-974).

Los permisos no se simulan: el empleado tiene el permiso de ver los
proveedores (D-806); "cajero" representa un rol sin ese permiso. Los catálogos
se cargan con las operaciones del modelo, y los archivos van a una carpeta
temporal, no a media/.
"""

import html
import re
import time
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import ArchivoExcel, CatalogoPrecios, Proveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .catalogos import TRES_PRODUCTOS, xlsx
from .test_catalogo import FILAS_LT, inventario_manual  # noqa: F401 (fixture)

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
        # Por nombre, con el código del proveedor y el del sistema (D-953): el
        # inventario no tiene estos productos, así que no hay código del sistema.
        assert filas(respuesta) == [
            ["cem001", "—", "bolsa de cemento 25 kg", "$ 8.200,00"],
            ["tor001", "—", "caja de tornillos 6x40", "$ 950,00"],
            ["tor002", "—", "caja de tornillos 8x60", "$ 1.200,50"],
        ]
        contenido = pagina(respuesta)
        assert f'href="{reverse(URL_DESCARGAR, args=[perez.pk])}"' in contenido
        assert re.search(r"<a\b[^>]*>\s*descargar\s*</a>", contenido)
        assert re.search(r"<button\b[^>]*>\s*cerrar\s*</button>", contenido)
        assert anuncios == []

    def test_un_producto_sin_codigo_del_sistema(self, cliente, lopez):
        """[CP-1538]"""
        # Ya no hay productos sin nombre (D-968): uno sin código del sistema.
        lopez.cargar_catalogo(xlsx([("LP-01", "Pincel 2 pulgadas", 950)], nombre="lopez.xlsx"))

        respuesta = ver(cliente, lopez.pk)

        assert "1 producto " in texto(respuesta)
        assert "1 productos" not in texto(respuesta)
        assert filas(respuesta) == [["lp-01", "—", "pincel 2 pulgadas", "$ 950,00"]]

    def test_se_muestra_el_catalogo_mas_reciente(self, cliente, perez):
        """[CP-1539]"""
        # TOR001 sigue; ABC001 es nuevo: se guarda después, pero va primero por su nombre.
        # TOR002 y CEM001 no vienen: se conservan (D-952).
        nuevo = [("TOR001", "Caja de tornillos 6x40", 950), ("ABC001", "Abrazadera", 10)]
        with freeze_time("2026-11-12 15:30"):  # 12:30 en Buenos Aires
            perez.cargar_catalogo(xlsx(nuevo, nombre="lista_nueva.xlsx"))

        respuesta = ver(cliente, perez.pk)

        assert "catálogo: lista_nueva.xlsx, subido el 12/11/2026 a las 12:30" in texto(respuesta)
        assert filas(respuesta) == [
            ["abc001", "—", "abrazadera", "$ 10,00"],
            ["cem001", "—", "bolsa de cemento 25 kg", "$ 8.200,00"],
            ["tor001", "—", "caja de tornillos 6x40", "$ 950,00"],
            ["tor002", "—", "caja de tornillos 8x60", "$ 1.200,50"],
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


# ############################################################################
# 28. LA VENTANA DEL CATÁLOGO CON LOS DOS CÓDIGOS — D-953
# ############################################################################


class TestLaVentanaConLosDosCodigos:
    def test_la_ventana_del_catalogo_con_los_dos_codigos(self, cliente, lopez):
        """[CP-1720]"""
        from apps.proveedores.models import CatalogoPrecios, ItemCatalogoPrecios

        lopez.cargar_catalogo(xlsx([("X", "x", 1)], nombre="lopez.xlsx"))
        catalogo = CatalogoPrecios.objects.get(proveedor=lopez)
        catalogo.items.all().delete()
        for prov, sistema, nombre, precio in (
            ("LT-02", "CEM001", "Bolsa de cemento 25 kg", "8200.00"),
            ("LT-01", "TOR001", "Caja de tornillos 6x40", "950.00"),
            ("LT-04", "", "Pincel 2 pulgadas", "300.00"),
        ):
            ItemCatalogoPrecios.objects.create(
                catalogo=catalogo,
                cod_prod_prov=prov,
                cod_producto=sistema,
                nombre_producto=nombre,
                precio_compra=precio,
            )

        respuesta = ver(cliente, lopez.pk)

        encabezados = re.findall(r"<th\b[^>]*>(.*?)</th>", pagina(respuesta), re.S)
        assert [re.sub(r"\s+", " ", e).strip() for e in encabezados] == [
            "código del proveedor",
            "código del sistema",
            "nombre",
            "precio de compra",
        ]
        assert filas(respuesta) == [
            ["lt-02", "cem001", "bolsa de cemento 25 kg", "$ 8.200,00"],
            ["lt-01", "tor001", "caja de tornillos 6x40", "$ 950,00"],
            ["lt-04", "—", "pincel 2 pulgadas", "$ 300,00"],
        ]


# ############################################################################
# 41 a 46. LA EDICIÓN MANUAL DEL CATÁLOGO — CU-36, RF-08, D-970 a D-974
# ############################################################################

URL_EDITAR = "proveedores:editar_catalogo"
URL_CONFIRMAR_CATALOGO = "proveedores:confirmar_catalogo"
URL_VOLVER_CATALOGO = "proveedores:volver_catalogo"
URL_APLICAR_CATALOGO = "proveedores:aplicar_catalogo"
URL_GRAFICO = "proveedores:grafico"

CAMBIO = "el catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar."
SIN_ACCESO = "no tiene acceso para modificar proveedores."
PREGUNTA = "¿está seguro de que quiere modificar el catálogo de distribuidora pérez s.r.l.?"


def pedir_edicion(cliente, proveedor_pk):
    """El botón "Modificar catálogo manualmente": el modo edición (pedido de HTMX)."""
    return cliente.get(reverse(URL_EDITAR, args=[proveedor_pk]), HTTP_HX_REQUEST="true")


def enviar_edicion(cliente, nombre, proveedor_pk, datos):
    return cliente.post(reverse(nombre, args=[proveedor_pk]), datos, HTTP_HX_REQUEST="true")


def envio(proveedor, *cambios, **antes):
    """
    Lo que envía el modo edición: solo las filas cambiadas, en listas
    paralelas, con lo nuevo y lo que mostraba (lo de la base, salvo que se
    indique otra cosa por código del proveedor).
    """
    actual = {
        item.cod_prod_prov: (item.cod_producto, item.nombre_producto, f"{item.precio_compra:.2f}")
        for item in CatalogoPrecios.objects.get(proveedor=proveedor).items.all()
    }
    datos = {
        clave: []
        for clave in (
            "fila",
            "cod_producto",
            "nombre",
            "precio",
            "antes_cod_producto",
            "antes_nombre",
            "antes_precio",
        )
    }
    for fila, codigo, nombre, precio in cambios:
        mostrado = antes.get(fila.replace("-", "_"), actual.get(fila, ("", "", "0.00")))
        datos["fila"].append(fila)
        datos["cod_producto"].append(codigo)
        datos["nombre"].append(nombre)
        datos["precio"].append(precio)
        datos["antes_cod_producto"].append(mostrado[0])
        datos["antes_nombre"].append(mostrado[1])
        datos["antes_precio"].append(mostrado[2])
    return datos


def ocultos_en_listas(respuesta):
    """Los campos ocultos de la confirmación (sin el token), como listas por nombre."""
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


def filas_editables(respuesta):
    """
    Las filas del modo edición: el código del proveedor (el texto de la primera
    celda) y los valores de sus campos (código del sistema, nombre y precio).
    """
    contenido = respuesta.content.decode()
    cuerpo = re.search(r"<tbody\b.*?</tbody>", contenido, re.S).group(0)
    resultado = []
    for fila in re.findall(r"<tr\b.*?</tr>", cuerpo, re.S):
        primera = re.search(r"<td\b[^>]*>(.*?)</td>", fila, re.S).group(1)
        valores = [
            html.unescape(re.search(r'value="([^"]*)"', campo).group(1))
            for campo in re.findall(r'<input\b[^>]*type="(?:text|number)"[^>]*>', fila)
        ]
        resultado.append(
            [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", primera))).strip()] + valores
        )
    return resultado


def fila_de(respuesta, codigo):
    """El texto de la fila del modo edición con ese código del proveedor."""
    contenido = respuesta.content.decode()
    cuerpo = re.search(r"<tbody\b.*?</tbody>", contenido, re.S).group(0)
    [fila] = [
        f for f in re.findall(r"<tr\b.*?</tr>", cuerpo, re.S) if f">{codigo}<" in f.replace(" ", "")
    ]
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fila))).lower()


def es_el_modo_edicion(respuesta):
    return "<tbody" in respuesta.content.decode() and bool(filas_editables(respuesta)[0][1:])


def del_catalogo(proveedor):
    """{código del proveedor: (código del sistema, nombre, precio)}, de la base."""
    return {
        item.cod_prod_prov: (item.cod_producto, item.nombre_producto, item.precio_compra)
        for item in CatalogoPrecios.objects.get(proveedor=proveedor).items.all()
    }


@pytest.fixture
def gerente_cliente(client, db):
    """Una sesión del gerente: tiene el permiso de modificar proveedores."""
    client.force_login(
        crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")
    )
    return client


@pytest.fixture
def empleado_cliente(db):
    otro = Client()
    otro.force_login(
        crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado2@gama.com")
    )
    return otro


@pytest.fixture
def perez_lt(db, inventario_manual):
    """
    Pérez (activo) con LT-01 (TOR001), LT-02 (CEM001) y LT-04 (Pincel 2
    pulgadas, sin código del sistema), cargado de lista_perez.xlsx.
    """
    proveedor = Proveedor.crear(
        "Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "Av. San Martín 1234, Salta", ""
    )
    with freeze_time("2026-11-10 12:00"):
        proveedor.cargar_catalogo(xlsx(FILAS_LT))
    return proveedor


# ---------------------------------------------------------------------------- 41. el botón


class TestElBotonModificarCatalogo:
    def test_el_boton_con_el_permiso(self, gerente_cliente, perez_lt):
        """[CP-1782] paso 1"""
        contenido = pagina(ver(gerente_cliente, perez_lt.pk))

        boton = re.search(
            r"<button\b[^>]*>\s*modificar catálogo manualmente\s*</button>", contenido
        )
        assert boton
        assert reverse(URL_EDITAR, args=[perez_lt.pk]) in boton.group(0)
        # Abajo a la izquierda: antes de "Descargar" y "Cerrar".
        assert boton.start() < contenido.index(">descargar<")

    def test_sin_el_boton(self, empleado_cliente, gerente_cliente, perez_lt, lopez):
        """[CP-1782] pasos 2 a 4"""
        sin_boton = [
            ver(empleado_cliente, perez_lt.pk),
            ver(gerente_cliente, lopez.pk),
        ]
        Proveedor.objects.filter(pk=perez_lt.pk).update(baja=True)
        sin_boton.append(ver(gerente_cliente, perez_lt.pk))

        for respuesta in sin_boton:
            assert "modificar catálogo manualmente" not in texto(respuesta)

    def test_el_servidor_controla_el_permiso(self, empleado_cliente, perez_lt):
        """[CP-1783] paso 1"""
        antes = del_catalogo(perez_lt)
        datos = envio(perez_lt, ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00"))

        respuestas = [pedir_edicion(empleado_cliente, perez_lt.pk)] + [
            enviar_edicion(empleado_cliente, url, perez_lt.pk, datos)
            for url in (URL_CONFIRMAR_CATALOGO, URL_VOLVER_CATALOGO, URL_APLICAR_CATALOGO)
        ]

        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta)
        assert del_catalogo(perez_lt) == antes

    def test_sin_sesion(self, client, perez_lt):
        """[CP-1783] paso 2"""
        respuesta = client.get(reverse(URL_EDITAR, args=[perez_lt.pk]))
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_dado_de_baja_o_inexistente(self, gerente_cliente, perez_lt):
        """[CP-1783] pasos 3 y 4"""
        Proveedor.objects.filter(pk=perez_lt.pk).update(baja=True)

        assert "el proveedor ya está dado de baja." in texto(
            pedir_edicion(gerente_cliente, perez_lt.pk)
        )
        assert "el proveedor no existe." in texto(pedir_edicion(gerente_cliente, 999999))


# ---------------------------------------------------------------------------- 42. el modo edición


class TestElModoEdicion:
    def test_el_modo_edicion(self, gerente_cliente, perez_lt):
        """[CP-1784]"""
        respuesta = pedir_edicion(gerente_cliente, perez_lt.pk)

        assert filas_editables(respuesta) == [
            ["LT-02", "CEM001", "Bolsa de cemento 25 kg", "8200.00"],
            ["LT-01", "TOR001", "Caja de tornillos 6x40", "950.00"],
            ["LT-04", "", "Pincel 2 pulgadas", "300.00"],
        ]
        contenido = pagina(respuesta)
        assert re.search(r"<button\b[^>]*>\s*aceptar\s*</button>", contenido)
        cancelar = re.search(r"<button\b[^>]*>\s*cancelar\s*</button>", contenido)
        assert cancelar and reverse(URL_VER, args=[perez_lt.pk]) in cancelar.group(0)


# ---------------------------------------------------------------------------- 43. la confirmación


class TestLaConfirmacionDelCatalogo:
    def test_aceptar_pide_la_confirmacion(self, gerente_cliente, perez_lt):
        """[CP-1785]"""
        datos = envio(
            perez_lt,
            ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00"),
            ("LT-04", "PIN002", "Pincel de cerda 2 pulgadas", "300.00"),
        )

        respuesta = enviar_edicion(gerente_cliente, URL_CONFIRMAR_CATALOGO, perez_lt.pk, datos)

        contenido = texto(respuesta)
        assert PREGUNTA in contenido
        assert "lt-01: precio 950,00 → 990,00" in contenido
        assert (
            'lt-04: código del sistema — → pin002; nombre "pincel 2 pulgadas" → '
            '"pincel de cerda 2 pulgadas"'
        ) in contenido
        assert ocultos_en_listas(respuesta)["fila"] == ["LT-01", "LT-04"]
        assert del_catalogo(perez_lt)["LT-01"][2] == Decimal("950.00")

    def test_sin_cambios(self, gerente_cliente, perez_lt):
        """[CP-1786]"""
        datos = envio(perez_lt, ("LT-01", "TOR001", "Caja de tornillos 6x40", "950.00"))

        respuesta = enviar_edicion(gerente_cliente, URL_CONFIRMAR_CATALOGO, perez_lt.pk, datos)

        assert "no se modificó ninguna fila." in texto(respuesta)
        assert PREGUNTA not in texto(respuesta)
        assert es_el_modo_edicion(respuesta)

    def test_cancelar_de_la_confirmacion_vuelve_con_lo_cargado(self, gerente_cliente, perez_lt):
        """[CP-1787]"""
        confirmacion = enviar_edicion(
            gerente_cliente,
            URL_CONFIRMAR_CATALOGO,
            perez_lt.pk,
            envio(perez_lt, ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00")),
        )

        respuesta = enviar_edicion(
            gerente_cliente, URL_VOLVER_CATALOGO, perez_lt.pk, ocultos_en_listas(confirmacion)
        )

        assert ["LT-01", "TOR001", "Caja de tornillos 6x40", "990.00"] in filas_editables(respuesta)
        assert del_catalogo(perez_lt)["LT-01"][2] == Decimal("950.00")


# ---------------------------------------------------------------------------- 44. errores


class TestLosErroresDelCatalogo:
    def test_errores_en_las_filas(self, gerente_cliente, perez_lt):
        """[CP-1788]"""
        antes = del_catalogo(perez_lt)
        datos = envio(
            perez_lt,
            ("LT-04", "ZZZ999", "Pincel 2 pulgadas", "300.00"),
            ("LT-01", "TOR001", "", "950.00"),
        )

        respuesta = enviar_edicion(gerente_cliente, URL_CONFIRMAR_CATALOGO, perez_lt.pk, datos)

        assert es_el_modo_edicion(respuesta)
        assert "el código no existe en el inventario." in fila_de(respuesta, "LT-04")
        assert "el nombre es obligatorio." in fila_de(respuesta, "LT-01")
        assert ["LT-04", "ZZZ999", "Pincel 2 pulgadas", "300.00"] in filas_editables(respuesta)
        assert del_catalogo(perez_lt) == antes

    def test_el_catalogo_cambio_mientras_se_editaba(self, gerente_cliente, perez_lt):
        """[CP-1789]"""
        confirmacion = enviar_edicion(
            gerente_cliente,
            URL_CONFIRMAR_CATALOGO,
            perez_lt.pk,
            envio(perez_lt, ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00")),
        )
        perez_lt.cargar_catalogo(
            xlsx([("LT-01", "Caja de tornillos 6x40", 1000)], nombre="nuevo.xlsx")
        )

        respuesta = enviar_edicion(
            gerente_cliente, URL_APLICAR_CATALOGO, perez_lt.pk, ocultos_en_listas(confirmacion)
        )

        assert CAMBIO in texto(respuesta)
        assert ["LT-01", "TOR001", "Caja de tornillos 6x40", "1000.00"] in filas_editables(
            respuesta
        )
        assert del_catalogo(perez_lt)["LT-01"][2] == Decimal("1000.00")

    @pytest.mark.parametrize("caso", ["fila_ajena", "listas_desparejas", "fila_repetida"])
    def test_datos_alterados(self, gerente_cliente, perez_lt, caso):
        """[CP-1790]"""
        antes = del_catalogo(perez_lt)
        if caso == "fila_ajena":
            datos = envio(perez_lt, ("LT-99", "", "Martillo carpintero 16 oz", "9800.00"))
        elif caso == "fila_repetida":
            # Agregado por la mutación 17 (respuesta 474): la misma fila dos veces.
            datos = envio(
                perez_lt,
                ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00"),
                ("LT-01", "TOR001", "Caja de tornillos 6x40", "1000.00"),
            )
        else:
            datos = envio(
                perez_lt,
                ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00"),
                ("LT-04", "", "Pincel 2 pulgadas", "320.00"),
            )
            datos["precio"] = datos["precio"][:1]

        respuesta = enviar_edicion(gerente_cliente, URL_CONFIRMAR_CATALOGO, perez_lt.pk, datos)

        assert CAMBIO in texto(respuesta)
        assert es_el_modo_edicion(respuesta)
        assert del_catalogo(perez_lt) == antes


# ---------------------------------------------------------------------------- 45. el registro


class TestElRegistroDelCatalogo:
    def test_aceptar_registra_y_anuncia(self, gerente_cliente, perez_lt, anuncios):
        """[CP-1791]"""
        confirmacion = enviar_edicion(
            gerente_cliente,
            URL_CONFIRMAR_CATALOGO,
            perez_lt.pk,
            envio(perez_lt, ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00")),
        )

        respuesta = enviar_edicion(
            gerente_cliente, URL_APLICAR_CATALOGO, perez_lt.pk, ocultos_en_listas(confirmacion)
        )

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert 'catálogo de "distribuidora pérez s.r.l." modificado con éxito.' in texto(
            gerente_cliente.get(reverse(URL))
        )
        assert del_catalogo(perez_lt)["LT-01"][2] == Decimal("990.00")
        manuales = [a for a in anuncios if a["operacion"] == "Modificación manual de catálogo"]
        assert [(a["detalle"], a["exito"]) for a in manuales] == [
            ("Distribuidora Pérez S.R.L.: 1 fila (LT-01)", True)
        ]

    def test_falla_inesperada(self, gerente_cliente, perez_lt, anuncios):
        """[CP-1792]"""
        from unittest.mock import patch

        from django.db import DatabaseError

        from apps.proveedores.models import ItemCatalogoPrecios

        confirmacion = enviar_edicion(
            gerente_cliente,
            URL_CONFIRMAR_CATALOGO,
            perez_lt.pk,
            envio(perez_lt, ("LT-01", "TOR001", "Caja de tornillos 6x40", "990.00")),
        )

        with patch.object(ItemCatalogoPrecios, "save", side_effect=DatabaseError("sin conexión")):
            respuesta = enviar_edicion(
                gerente_cliente,
                URL_APLICAR_CATALOGO,
                perez_lt.pk,
                ocultos_en_listas(confirmacion),
            )

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert "no se pudo modificar el catálogo." in texto(gerente_cliente.get(reverse(URL)))
        assert del_catalogo(perez_lt)["LT-01"][2] == Decimal("950.00")
        manuales = [a for a in anuncios if a["operacion"] == "Modificación manual de catálogo"]
        assert [a["exito"] for a in manuales] == [False]


# ---------------------------------------------------------------------------- 46. el recorrido


class TestElRecorridoDeLaEdicionManual:
    def test_de_la_edicion_manual_al_grafico(self, gerente_cliente, perez_lt):
        """[CP-1793]"""
        # Paso 1: "Ver catálogo" y el botón de la edición manual.
        ventana = pagina(ver(gerente_cliente, perez_lt.pk))
        assert reverse(URL_EDITAR, args=[perez_lt.pk]) in ventana
        assert es_el_modo_edicion(pedir_edicion(gerente_cliente, perez_lt.pk))

        # Paso 2: LT-04 con el código PIN002 y "Aceptar".
        confirmacion = enviar_edicion(
            gerente_cliente,
            URL_CONFIRMAR_CATALOGO,
            perez_lt.pk,
            envio(perez_lt, ("LT-04", "PIN002", "Pincel 2 pulgadas", "300.00")),
        )
        assert "lt-04: código del sistema — → pin002" in texto(confirmacion)

        # Paso 3: "Aceptar" de la confirmación.
        respuesta = enviar_edicion(
            gerente_cliente, URL_APLICAR_CATALOGO, perez_lt.pk, ocultos_en_listas(confirmacion)
        )
        assert respuesta.headers.get("HX-Refresh") == "true"

        # Paso 4: el gráfico de PIN002 muestra la oferta de Pérez.
        from apps.inventario.models import ProductoEmpaquetado

        pincel = ProductoEmpaquetado.objects.get(cod_producto="PIN002")
        grafico = gerente_cliente.get(
            reverse(URL_GRAFICO), {"producto": pincel.pk}, HTTP_HX_REQUEST="true"
        )
        contenido = texto(grafico)
        assert "distribuidora pérez s.r.l." in contenido
        assert "$ 300,00" in contenido
