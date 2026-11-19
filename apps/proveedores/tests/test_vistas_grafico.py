"""
Pruebas de la pestaña del gráfico de precios: la búsqueda del producto, el
gráfico comparativo y aplicar un precio de compra (CU-38, CU-39, CU-40, RF-11)
— Gestión Gama.

Pruebas de integración: cada una usa la pantalla con el cliente de pruebas de
Django, como lo haría el navegador (la búsqueda y el gráfico se piden con HTMX;
"Aplicar precio" abre una confirmación), y verifica lo que recibe el usuario,
lo que queda en el inventario y lo que se anuncia.

Fuentes: CU-38, CU-39, CU-40, CO-44 a CO-46 y sus DSD, RF-11, RF-20 y las
decisiones del autor D-870 a D-880.

Los permisos no se simulan: el empleado tiene el permiso de ver los
proveedores y el de modificar productos; "cajero" representa un rol al que le
falta alguno. Los productos se crean con las operaciones del inventario y los
catálogos se cargan con las del modelo de proveedores; los archivos van a una
carpeta temporal, no a media/.
"""

import html
import imaplib
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    Tamano,
)
from apps.proveedores.models import ItemCatalogoPrecios, Proveedor
from apps.proveedores.tasks import revisar_catalogos_por_correo
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .catalogos import xlsx
from .test_buzon import CasillaSimulada, correo

URL_PROVEEDORES = "proveedores:proveedores"
URL_GRAFICO = "proveedores:grafico"
URL_SUGERENCIAS = "proveedores:sugerencias_grafico"
URL_CONFIRMAR = "proveedores:confirmar_precio"
URL_APLICAR = "proveedores:aplicar_precio"

CAMBIO = "la oferta cambió: vuelva a consultar el gráfico."


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def grafico(cliente, producto_pk):
    """El gráfico de un producto, como al elegir una sugerencia (pedido de HTMX)."""
    return cliente.get(reverse(URL_GRAFICO), {"producto": producto_pk}, HTTP_HX_REQUEST="true")


def sugerencias(cliente, q, criterio="nombre"):
    return cliente.get(
        reverse(URL_SUGERENCIAS), {"q": q, "criterio": criterio}, HTTP_HX_REQUEST="true"
    )


def confirmar(cliente, item, producto):
    return cliente.get(
        reverse(URL_CONFIRMAR), {"item": item.pk, "producto": producto.pk}, HTTP_HX_REQUEST="true"
    )


def aplicar(cliente, datos):
    return cliente.post(reverse(URL_APLICAR), datos, HTTP_HX_REQUEST="true")


def ocultos(respuesta):
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados[nombre] = html.unescape(valor)
    return encontrados


def nombres_sugeridos(respuesta):
    """Las sugerencias de la lista desplegable, como se leen: "nombre – código"."""
    return [
        visible(boton)
        for boton in re.findall(
            r'<button\b[^>]*class="sugerencia-item".*?</button>', pagina(respuesta), re.S
        )
    ]


def filas(respuesta):
    """Las filas del gráfico: (proveedor, nombre en su catálogo, ancho de la barra, precio)."""
    resultado = []
    for fila in pagina(respuesta).split('class="grafico-fila"')[1:]:
        celdas = re.findall(r'<span class="grafico-([a-z]+)"[^>]*>(.*?)</span>', fila, re.S)
        datos = {clase: visible(contenido) for clase, contenido in celdas}
        ancho = re.search(r'style="width: ([0-9.]+%)"', fila).group(1)
        resultado.append((datos["proveedor"], datos["producto"], ancho, datos["precio"]))
    return resultado


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def item(proveedor, codigo):
    return ItemCatalogoPrecios.objects.get(catalogo__proveedor=proveedor, cod_producto=codigo)


def con_catalogo(nombre, correo, filas_catalogo):
    """
    Un proveedor con ese catálogo, con cada fila ya vinculada al producto del
    inventario que tiene su mismo código (D-952): primero se carga una lista con
    los nombres del inventario, que vincula las filas, y después el catálogo,
    con sus precios. Como un catálogo nuevo ya no cambia los nombres (D-969),
    los nombres del proveedor se ponen directamente en la base.
    """
    proveedor = Proveedor.crear(nombre, correo, "", "")
    del_inventario = dict(Producto.objects.values_list("cod_producto", "nombre"))
    vinculos = [
        (codigo, del_inventario[codigo], precio)
        for codigo, _, precio in filas_catalogo
        if codigo in del_inventario
    ]
    if vinculos:
        proveedor.cargar_catalogo(xlsx(vinculos, nombre="vinculos.xlsx"))
    proveedor.cargar_catalogo(xlsx(filas_catalogo, nombre=f"{correo.split('@')[0]}.xlsx"))
    for codigo, nombre_catalogo, _ in filas_catalogo:
        ItemCatalogoPrecios.objects.filter(
            catalogo__proveedor=proveedor, cod_prod_prov=codigo
        ).update(nombre_producto=nombre_catalogo)
    return proveedor


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = str(tmp_path)
    return tmp_path


@pytest.fixture
def empleado(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, empleado):
    """Una sesión del empleado: ve los proveedores y modifica productos."""
    client.force_login(empleado)
    return client


def cliente_con(rol):
    otro = Client()
    otro.force_login(crear_usuario(roles=[rol], correo_usuario="cajero@gama.com"))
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
def datos_producto(db):
    """Datos válidos para dar de alta un producto empaquetado (fórmula de 2,24)."""
    FormulaCalculo.obtener_formula()
    return {
        "marca": Marca.objects.create(nombre="Stanley"),
        "modelo": Modelo.objects.create(nombre="STHT"),
        "categoria": Categoria.objects.create(nombre="Herramientas"),
        "tamano": Tamano.objects.create(nombre="Mediano"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": False,
        "cant_paquete": Decimal("100"),
        "cant_reposicion": 10,
        "cant_stock": Decimal("20"),
        "umbral_minimo": 5,
    }


@pytest.fixture
def martillo(datos_producto):
    """Martillo carpintero (MAR001), a 1000: se vende a 2240,00."""
    return ProductoEmpaquetado.crear(
        **dict(datos_producto, nombre="Martillo carpintero", cod_producto="MAR001")
    )


@pytest.fixture
def clavos(datos_producto):
    """Caja de clavos 2 pulgadas (CLV001), fraccionable (CLV001F, 100 unidades), a 1000."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_producto,
            nombre="Caja de clavos 2 pulgadas",
            cod_producto="CLV001",
            es_fraccionable=True,
            cod_fraccionable="CLV001F",
        )
    )


@pytest.fixture
def ofertas(martillo, clavos):
    """
    Los catálogos de la imagen del autor: tres proveedores con MAR001; el
    primero, también con CLV001. Uno dado de baja y uno con MAR001 a 0 y otro
    código parecido no cuentan.
    """
    p1 = con_catalogo(
        "Proveedor 1",
        "p1@prov.com",
        [
            ("MAR001", "Martillo carpintero 27 mm", 1050.32),
            ("CLV001", "Caja de clavos de 2 pulgadas", 950),
        ],
    )
    p2 = con_catalogo(
        "Proveedor 2", "p2@prov.com", [("MAR001", "Martillo de carpintero FatMax", 2900)]
    )
    p3 = con_catalogo(
        "Proveedor 3", "p3@prov.com", [("MAR001", "Martillo carpintero mango madera", 705.31)]
    )
    p4 = con_catalogo("Proveedor 4", "p4@prov.com", [("MAR001", "Martillo barato", 500)])
    p4.dar_baja()
    p5 = con_catalogo(
        "Proveedor 5",
        "p5@prov.com",
        [("MAR001", "Martillo sin precio", 0), ("MAR0011", "Martillo grande", 100)],
    )
    return {"p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5}


# ############################################################################
# 8. LA PESTAÑA DEL GRÁFICO DE PRECIOS — CU-38, RF-11, D-870
# ############################################################################


class TestLaPestanaDelGrafico:
    def test_la_pantalla(self, cliente):
        """[CP-1554]"""
        respuesta = cliente.get(reverse(URL_GRAFICO))

        contenido = pagina(respuesta)
        pestanas = {
            re.search(r'href="([^"]*)"', etiqueta).group(1): etiqueta
            for etiqueta in re.findall(r'<a\b[^>]*role="tab"[^>]*>', contenido)
        }
        assert 'aria-selected="true"' in pestanas[reverse(URL_GRAFICO)]
        assert 'aria-selected="false"' in pestanas[reverse(URL_PROVEEDORES)]
        assert re.search(r'<input\b[^>]*name="q"[^>]*placeholder="buscar producto"', contenido)
        criterio = re.search(r'<select\b[^>]*name="criterio".*?</select>', contenido, re.S).group(0)
        assert re.search(r'<option value="nombre" selected>\s*nombre\s*</option>', criterio)
        assert re.search(r'<option value="codigo">\s*código\s*</option>', criterio)
        # Las sugerencias, como lista desplegable debajo del buscador.
        assert re.search(
            r'<div\b[^>]*id="sugerencias-grafico"[^>]*class="sugerencias-producto"', contenido
        )
        # El recuadro del gráfico se ve antes de elegir un producto.
        recuadro = re.search(r'<div\b[^>]*id="grafico"[^>]*>', contenido).group(0)
        assert 'class="panel' in recuadro
        assert "seleccione un producto para empezar a comparar precios" in texto(respuesta)
        assert "viendo:" not in texto(respuesta)

    def test_sin_permiso_y_sin_sesion(self, client, db):
        """[CP-1555]"""
        cajero = cliente_con(rol_sin_permiso("proveedores.ver_proveedores"))
        assert "no tiene acceso" in texto(cajero.get(reverse(URL_GRAFICO)))
        assert "no tiene acceso a los proveedores." in texto(
            cajero.get(reverse(URL_SUGERENCIAS), {"q": "mar"}, HTTP_HX_REQUEST="true")
        )

        assert client.get(reverse(URL_GRAFICO)).url.startswith(reverse("usuarios:login"))
        respuesta = client.get(reverse(URL_SUGERENCIAS), {"q": "mar"}, HTTP_HX_REQUEST="true")
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_ver_los_proveedores_no_se_aplica(self, martillo, ofertas):
        """[CP-1555] paso 3"""
        # Tiene el permiso de modificar productos, pero no el de ver los proveedores.
        cajero = cliente_con(rol_sin_permiso("proveedores.ver_proveedores"))
        oferta = item(ofertas["p3"], "MAR001")

        assert "no tiene acceso a los proveedores." in texto(confirmar(cajero, oferta, martillo))
        respuesta = aplicar(cajero, datos_de(oferta, martillo))
        assert "no tiene acceso a los proveedores." in texto(respuesta)
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("1000.00")


# ############################################################################
# 9. LA BÚSQUEDA DEL PRODUCTO — CU-38, CO-44, D-871
# ############################################################################


class TestLaBusqueda:
    def test_por_nombre(self, cliente, martillo, clavos, datos_producto):
        """[CP-1556]"""
        ProductoEmpaquetado.crear(
            **dict(datos_producto, nombre="Martillo de goma", cod_producto="MAR002")
        ).dar_baja()

        respuesta = sugerencias(cliente, "MARTILLO")

        assert nombres_sugeridos(respuesta) == ["martillo carpintero – mar001"]
        assert f'hx-get="{reverse(URL_GRAFICO)}?producto={martillo.pk}"' in pagina(respuesta)
        # El fraccionado no se ofrece: no tiene precio de compra.
        assert nombres_sugeridos(sugerencias(cliente, "clavos")) == [
            "caja de clavos 2 pulgadas – clv001"
        ]

    def test_por_codigo(self, cliente, martillo, clavos):
        """[CP-1557]"""
        assert nombres_sugeridos(sugerencias(cliente, "clv", "codigo")) == [
            "caja de clavos 2 pulgadas – clv001"
        ]
        assert nombres_sugeridos(sugerencias(cliente, "carpintero", "codigo")) == []

    def test_hasta_diez_sugerencias(self, cliente, datos_producto):
        """[CP-1558]"""
        for numero in range(12, 0, -1):
            ProductoEmpaquetado.crear(
                **dict(
                    datos_producto, nombre=f"Tornillo {numero:02d}", cod_producto=f"TOR{numero:03d}"
                )
            )

        assert nombres_sugeridos(sugerencias(cliente, "tornillo")) == [
            f"tornillo {numero:02d} – tor{numero:03d}" for numero in range(1, 11)
        ]

    def test_sin_texto_o_sin_coincidencias(self, cliente, martillo):
        """[CP-1559]"""
        escriba = "escriba el nombre o el código del producto."
        ninguno = "no se encontraron productos que coincidan con la búsqueda."
        for vacio in ("   ", ""):
            respuesta = sugerencias(cliente, vacio)
            assert nombres_sugeridos(respuesta) == []
            assert escriba in texto(respuesta)
            assert ninguno not in texto(respuesta)
        assert ninguno in texto(sugerencias(cliente, "zzz"))

    def test_un_criterio_que_no_se_puede_validar(self, cliente, martillo):
        """[CP-1560]"""
        assert nombres_sugeridos(sugerencias(cliente, "martillo", "otro")) == [
            "martillo carpintero – mar001"
        ]


# ############################################################################
# 10. EL GRÁFICO — CU-39, RF-11, D-872, D-873
# ############################################################################


class TestElGrafico:
    def test_el_grafico_de_la_imagen(self, cliente, martillo, ofertas):
        """[CP-1561]"""
        respuesta = grafico(cliente, martillo.pk)

        visible_ = texto(respuesta)
        assert "viendo: martillo carpintero · mar001" in visible_
        assert "mejor oferta: proveedor 3 · $ 705,31" in visible_
        assert "peor oferta: proveedor 2 · $ 2.900,00" in visible_
        assert filas(respuesta) == [
            ("proveedor 1", "martillo carpintero 27 mm", "36.22%", "$ 1.050,32"),
            ("proveedor 2", "martillo de carpintero fatmax", "100.00%", "$ 2.900,00"),
            ("proveedor 3", "martillo carpintero mango madera", "24.32%", "$ 705,31"),
        ]
        # La pantalla completa, con el producto en la dirección, muestra lo mismo.
        completa = cliente.get(reverse(URL_GRAFICO), {"producto": martillo.pk})
        assert len(filas(completa)) == 3

    def test_lo_que_no_entra_en_el_grafico(self, cliente, martillo, ofertas):
        """[CP-1562]"""
        respuesta = grafico(cliente, martillo.pk)

        nombres = [fila[0] for fila in filas(respuesta)]
        assert "proveedor 4" not in nombres  # dado de baja
        assert "proveedor 5" not in nombres  # a 0, y MAR0011 es otro código
        assert "proveedor 5" not in texto(respuesta)

    def test_una_unica_oferta(self, cliente, clavos, ofertas):
        """[CP-1563]"""
        visible_ = texto(grafico(cliente, clavos.pk))

        assert "única oferta: proveedor 1 · $ 950,00" in visible_
        assert "mejor oferta" not in visible_
        assert "peor oferta" not in visible_

    def test_empates(self, cliente, martillo, ofertas):
        """[CP-1564]"""
        con_catalogo("Proveedor 6", "p6@prov.com", [("MAR001", "Martillo", 705.31)])
        con_catalogo("Proveedor 7", "p7@prov.com", [("MAR001", "Martillo", 2900)])

        visible_ = texto(grafico(cliente, martillo.pk))

        assert "mejor oferta: proveedor 3 · $ 705,31" in visible_
        assert "peor oferta: proveedor 2 · $ 2.900,00" in visible_

    def test_sin_ofertas(self, cliente, datos_producto, ofertas):
        """[CP-1565]"""
        pinza = ProductoEmpaquetado.crear(
            **dict(datos_producto, nombre="Pinza universal", cod_producto="PIN001")
        )

        respuesta = grafico(cliente, pinza.pk)

        assert "viendo: pinza universal · pin001" in texto(respuesta)
        assert "el producto no está en el catálogo de ningún proveedor activo." in texto(respuesta)
        assert filas(respuesta) == []

    def test_un_producto_que_no_se_puede_comparar(self, cliente, martillo, clavos, ofertas):
        """[CP-1566]"""
        martillo.dar_baja()
        fraccionado = clavos.producto_fraccionado

        for valor in (martillo.pk, fraccionado.pk, 999999, "abc"):
            respuesta = grafico(cliente, valor)
            assert "el producto no existe." in texto(respuesta), valor
            assert filas(respuesta) == [], valor

    def test_los_botones_segun_el_permiso(self, cliente, martillo, ofertas):
        """[CP-1567]"""
        contenido = pagina(grafico(cliente, martillo.pk))
        oferta = item(ofertas["p3"], "MAR001")
        boton = re.search(
            r"<button\b[^>]*hx-get=\""
            + re.escape(f"{reverse(URL_CONFIRMAR)}?item={oferta.pk}&amp;producto={martillo.pk}")
            + r"\"[^>]*>",
            contenido,
        )
        assert boton, "falta el botón Aplicar precio de la oferta"
        assert 'hx-target="#modal-contenedor"' in boton.group(0)
        assert 'hx-push-url="false"' in boton.group(0)
        assert contenido.count("aplicar precio") == 3

        cajero = cliente_con(rol_sin_permiso("inventario.modificar_producto"))
        respuesta = grafico(cajero, martillo.pk)
        assert len(filas(respuesta)) == 3
        assert "aplicar precio" not in pagina(respuesta)
        assert "no tiene acceso para modificar productos." in texto(
            confirmar(cajero, oferta, martillo)
        )
        datos = {"item": oferta.pk, "producto": martillo.pk, "precio_confirmado": "705.31"}
        assert "no tiene acceso para modificar productos." in texto(aplicar(cajero, datos))
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("1000.00")


# ############################################################################
# 11. LA CONFIRMACIÓN — CU-40 pasos 1 y 2, CO-45, D-874 a D-876
# ############################################################################


class TestLaConfirmacion:
    def test_la_ventana(self, cliente, martillo, ofertas, anuncios):
        """[CP-1568]"""
        oferta = item(ofertas["p3"], "MAR001")

        respuesta = confirmar(cliente, oferta, martillo)

        visible_ = texto(respuesta)
        assert (
            "¿está seguro de que quiere aplicar el precio de compra de proveedor 3 a "
            "martillo carpintero (mar001)?" in visible_
        )
        assert "precio de compra actual: $ 1.000,00" in visible_
        assert "precio de compra nuevo: $ 705,31" in visible_
        assert "precio de venta nuevo: $ 1.579,89" in visible_
        assert "fraccionado" not in visible_
        assert "modificar también el nombre del producto" in visible_
        assert "nombre actual: martillo carpintero" in visible_
        assert "nombre en el catálogo: martillo carpintero mango madera" in visible_
        casilla = re.search(r'<input\b[^>]*name="modificar_nombre"[^>]*>', pagina(respuesta))
        assert casilla and 'type="checkbox"' in casilla.group(0)
        assert "checked" not in casilla.group(0)
        # Viajan los identificadores y el precio que se mostró, nunca el nombre.
        assert ocultos(respuesta) == {
            "item": str(oferta.pk),
            "producto": str(martillo.pk),
            "precio_confirmado": "705.31",
        }
        assert anuncios == []

    def test_con_un_fraccionado(self, cliente, clavos, ofertas):
        """[CP-1569]"""
        visible_ = texto(confirmar(cliente, item(ofertas["p1"], "CLV001"), clavos))

        assert "precio de venta nuevo: $ 2.128,00" in visible_  # 950 × 2,24
        assert "precio de venta nuevo del fraccionado: $ 21,28" in visible_  # 2128 / 100

    @pytest.mark.parametrize(
        "nombre_catalogo, aviso",
        [
            ("Martillo carpintero", "el nombre del producto ya es igual al del catálogo"),
            ("n" * 90, "el nombre del producto en el catálogo supera los 89 caracteres."),
        ],
        ids=["igual", "mas_de_89"],
    )
    def test_avisos_en_lugar_de_la_casilla(self, cliente, martillo, nombre_catalogo, aviso):
        """[CP-1570]"""
        proveedor = con_catalogo("Proveedor 8", "p8@prov.com", [("MAR001", nombre_catalogo, 800)])

        respuesta = confirmar(cliente, item(proveedor, "MAR001"), martillo)

        assert aviso in texto(respuesta)
        assert 'name="modificar_nombre"' not in pagina(respuesta)
        assert "modificar también el nombre del producto" not in texto(respuesta)

    def test_una_oferta_o_un_producto_que_no_sirven(self, cliente, martillo, clavos, ofertas):
        """[CP-1571]"""
        for oferta in (
            item(ofertas["p1"], "CLV001"),  # de otro producto
            item(ofertas["p4"], "MAR001"),  # de un proveedor dado de baja
            item(ofertas["p5"], "MAR001"),  # a 0
        ):
            assert CAMBIO in texto(confirmar(cliente, oferta, martillo)), oferta.pk
        respuesta = cliente.get(
            reverse(URL_CONFIRMAR),
            {"item": 999999, "producto": martillo.pk},
            HTTP_HX_REQUEST="true",
        )
        assert CAMBIO in texto(respuesta)

        respuesta = cliente.get(
            reverse(URL_CONFIRMAR),
            {"item": item(ofertas["p1"], "CLV001").pk, "producto": clavos.producto_fraccionado.pk},
            HTTP_HX_REQUEST="true",
        )
        assert "el producto no existe." in texto(respuesta)


# ############################################################################
# 12. APLICAR EL PRECIO — CU-40 pasos 3 a 5, CO-46, D-877, D-879
# ############################################################################


def datos_de(oferta, producto, **cambios):
    datos = {
        "item": oferta.pk,
        "producto": producto.pk,
        "precio_confirmado": str(oferta.precio_compra),
    }
    datos.update(cambios)
    return datos


class TestAplicarElPrecio:
    def test_solo_el_precio(self, cliente, empleado, martillo, ofertas, anuncios):
        """[CP-1572]"""
        respuesta = aplicar(cliente, datos_de(item(ofertas["p3"], "MAR001"), martillo))

        assert recarga(respuesta)
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("705.31")
        assert martillo.precio_venta == Decimal("1579.89")
        assert martillo.nombre == "Martillo carpintero"
        assert anuncios == [
            {
                "usuario": empleado,
                "operacion": "Aplicación de precio de compra",
                "detalle": "Martillo carpintero (MAR001): $ 1.000,00 → $ 705,31, de Proveedor 3",
                "exito": True,
                "error": None,
            }
        ]
        pantalla = texto(cliente.get(reverse(URL_GRAFICO), {"producto": martillo.pk}))
        assert "precio de compra de martillo carpintero actualizado con éxito." in pantalla

    def test_con_el_nombre(self, cliente, clavos, ofertas, anuncios):
        """[CP-1573]"""
        datos = datos_de(item(ofertas["p1"], "CLV001"), clavos, modificar_nombre="on")

        respuesta = aplicar(cliente, datos)

        assert recarga(respuesta)
        clavos.refresh_from_db()
        fraccionado = clavos.producto_fraccionado
        fraccionado.refresh_from_db()
        assert (clavos.nombre, clavos.precio_compra) == (
            "Caja de clavos de 2 pulgadas",
            Decimal("950.00"),
        )
        assert fraccionado.nombre == "Caja de clavos de 2 pulgadas - a granel"
        assert fraccionado.precio_venta == Decimal("21.28")
        assert [a["detalle"] for a in anuncios] == [
            "Caja de clavos 2 pulgadas (CLV001): $ 1.000,00 → $ 950,00, de Proveedor 1; "
            "el nombre pasa a Caja de clavos de 2 pulgadas"
        ]
        pantalla = texto(cliente.get(reverse(URL_GRAFICO), {"producto": clavos.pk}))
        assert (
            "precio de compra y nombre de caja de clavos 2 pulgadas actualizados con éxito."
            in pantalla
        )

    @pytest.mark.parametrize(
        "nombre_catalogo", ["Martillo carpintero", "n" * 90], ids=["igual", "largo"]
    )
    def test_la_casilla_sin_un_nombre_que_se_pueda_usar(self, cliente, martillo, nombre_catalogo):
        """[CP-1574]"""
        proveedor = con_catalogo("Proveedor 8", "p8@prov.com", [("MAR001", nombre_catalogo, 800)])
        datos = datos_de(item(proveedor, "MAR001"), martillo, modificar_nombre="on")

        assert recarga(aplicar(cliente, datos))

        martillo.refresh_from_db()
        assert (martillo.nombre, martillo.precio_compra) == (
            "Martillo carpintero",
            Decimal("800.00"),
        )

    def test_la_oferta_cambio_al_aceptar(self, cliente, martillo, ofertas, anuncios):
        """[CP-1575]"""
        oferta = item(ofertas["p3"], "MAR001")
        datos = datos_de(oferta, martillo)
        alterados = dict(datos, precio_confirmado="1")
        assert CAMBIO in texto(aplicar(cliente, alterados))

        # Paso 2: el proveedor mandó otro precio.
        ofertas["p3"].cargar_catalogo(
            xlsx([("MAR001", "Martillo carpintero mango madera", 690)], nombre="nuevo.xlsx")
        )
        assert CAMBIO in texto(aplicar(cliente, datos))

        # Paso 3: el proveedor se dio de baja.
        ofertas["p2"].dar_baja()
        assert CAMBIO in texto(aplicar(cliente, datos_de(item(ofertas["p2"], "MAR001"), martillo)))

        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("1000.00")
        assert [a for a in anuncios if a["operacion"] == "Aplicación de precio de compra"] == []

    def test_el_producto_se_dio_de_baja(self, cliente, martillo, ofertas, anuncios):
        """[CP-1576]"""
        datos = datos_de(item(ofertas["p3"], "MAR001"), martillo)
        martillo.dar_baja()

        respuesta = aplicar(cliente, datos)

        assert not recarga(respuesta)
        assert "el producto está dado de baja." in texto(respuesta)
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("1000.00")

    def test_la_confirmacion_de_un_producto_dado_de_baja(self, cliente, martillo, ofertas):
        """[CP-1576] paso 2"""
        martillo.dar_baja()

        respuesta = confirmar(cliente, item(ofertas["p3"], "MAR001"), martillo)

        assert "el producto está dado de baja." in texto(respuesta)
        assert "¿está seguro" not in texto(respuesta)

    def test_el_precio_de_venta_superaria_el_maximo(self, cliente, martillo, ofertas, anuncios):
        """[CP-1577]"""
        FormulaCalculo.objects.update(ganancia=2147483647)

        respuesta = aplicar(cliente, datos_de(item(ofertas["p3"], "MAR001"), martillo))

        assert not recarga(respuesta)
        assert (
            "con la fórmula vigente, el precio de venta superaría el máximo permitido "
            "(9.999.999.999,99)." in texto(respuesta)
        )
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("1000.00")
        assert anuncios == []

    def test_una_falla_inesperada(self, cliente, martillo, ofertas, anuncios):
        """[CP-1578]"""
        datos = datos_de(item(ofertas["p3"], "MAR001"), martillo)

        with patch.object(ProductoEmpaquetado, "save", side_effect=DatabaseError("sin conexión")):
            respuesta = aplicar(cliente, datos)

        assert recarga(respuesta)
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("1000.00")
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Aplicación de precio de compra", False)
        ]
        pantalla = texto(cliente.get(reverse(URL_GRAFICO), {"producto": martillo.pk}))
        assert "no se pudo aplicar el precio de compra." in pantalla


# ############################################################################
# 27. EL RECORRIDO COMPLETO DE UN CATÁLOGO — CU-27, CU-28, CU-38 a CU-40, D-907
# ############################################################################


@pytest.mark.django_db
class TestRecorridoCompletoDeUnCatalogo:
    def test_del_catalogo_por_correo_al_precio_aplicado(self, settings, monkeypatch, martillo):
        """[CP-1630]"""
        gerente = crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")
        pantalla = Client()
        pantalla.force_login(gerente)

        # 1. El gerente da de alta a los dos proveedores, sin catálogo.
        for nombre, correo_proveedor in (
            ("Distribuidora Pérez", "ventas@perez.com.ar"),
            ("López Herramientas", "contacto@lopez.com"),
        ):
            confirmacion = pantalla.post(
                reverse("proveedores:confirmar_agregar_proveedor"),
                {
                    "nombre_proveedor": nombre,
                    "correo_proveedor": correo_proveedor,
                    "direccion_proveedor": "",
                    "telefono_proveedor": "",
                },
                HTTP_HX_REQUEST="true",
            )
            pantalla.post(
                reverse("proveedores:aplicar_agregar_proveedor"),
                ocultos(confirmacion),
                HTTP_HX_REQUEST="true",
            )
        assert Proveedor.objects.filter(baja=False).count() == 2

        # 2. Los dos mandan su catálogo por correo a la casilla de los catálogos.
        settings.CATALOGOS_IMAP_HOST = "imap.gama.com"
        settings.CATALOGOS_IMAP_PUERTO = 993
        settings.CATALOGOS_IMAP_USUARIO = "catalogos@gama.com"
        settings.CATALOGOS_IMAP_CONTRASENA = "clave-de-aplicacion"
        cache.delete("proveedores:revisando_catalogos")
        casilla = CasillaSimulada(
            correo(
                "Distribuidora Pérez <ventas@perez.com.ar>",
                adjuntos=[
                    ("perez.xlsx", xlsx([("MAR001", "Martillo carpintero", 1050.32)]).read())
                ],
            ),
            correo(
                "contacto@lopez.com",
                # El mismo nombre que en el inventario, con otras mayúsculas y espacios (D-952).
                adjuntos=[("lopez.xlsx", xlsx([("LP-27", "MARTILLO  Carpintero", 705.31)]).read())],
            ),
        )
        monkeypatch.setattr(imaplib, "IMAP4_SSL", casilla)

        # 3. La revisión programada se ejecuta, como la ejecuta Celery.
        revisar_catalogos_por_correo()
        assert casilla.sin_leer() == []

        # 4. En la pestaña del gráfico se busca el producto y se elige.
        busqueda = pantalla.get(
            reverse(URL_SUGERENCIAS),
            {"q": "martillo", "criterio": "nombre"},
            HTTP_HX_REQUEST="true",
        )
        assert f"?producto={martillo.pk}" in busqueda.content.decode()
        respuesta = grafico(pantalla, martillo.pk)
        assert sorted((fila[0], fila[3]) for fila in filas(respuesta)) == [
            ("distribuidora pérez", "$ 1.050,32"),
            ("lópez herramientas", "$ 705,31"),
        ]

        # 5. Aplica el precio de la mejor oferta: lo confirma y acepta.
        fila_de_lopez = pagina(respuesta).split('class="grafico-fila"')[1:]
        [fila_de_lopez] = [fila for fila in fila_de_lopez if "lópez herramientas" in fila]
        pedido = html.unescape(re.search(r'hx-get="([^"]+)"', fila_de_lopez).group(1))
        assert pedido.startswith(reverse(URL_CONFIRMAR))
        confirmacion = pantalla.get(pedido, HTTP_HX_REQUEST="true")
        respuesta = aplicar(pantalla, ocultos(confirmacion))
        assert recarga(respuesta)

        # El inventario queda con el precio de compra del catálogo recibido.
        martillo.refresh_from_db()
        assert martillo.precio_compra == Decimal("705.31")
