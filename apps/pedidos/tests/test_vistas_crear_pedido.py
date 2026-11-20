"""
Pruebas de la creación de un pedido a mano: la ventana para elegir el
proveedor, la de los productos con su buscador, la confirmación, cancelar, el
registro del pedido con el correo al proveedor y sus fallas (CU-101, CO-113 a
CO-116, RF-22, RF-23, imágenes del autor) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda registrado, el correo que sale y lo que se anuncia,
como las de la consulta de disponibilidad manual.

Fuentes: CU-101, CO-113 a CO-116, RF-20, RF-22, RF-23 y las decisiones del
autor D-1008 a D-1015. Los permisos no se simulan: el empleado tiene los tres
permisos de pedidos; el "Cajero", los del empleado menos el de realizar
pedidos. Los catálogos de los proveedores se guardan directamente en la base.
"""

import html
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core import mail
from django.core.exceptions import ValidationError
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.pedidos.models import ItemPedido, Pedido
from apps.proveedores.models import ItemCatalogoPrecios, Proveedor
from apps.proveedores.tests.test_vistas_consulta_manual import EnvioQueFallaPara
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .conftest import en_hora, guardar_catalogo

URL_PEDIDOS = "pedidos:pedidos"
URL_NUEVO = "pedidos:nuevo_pedido"  # la ventana "Crear pedido"
URL_PRODUCTOS = "pedidos:productos_pedido"  # "Aceptar" del proveedor
URL_BUSCAR = "pedidos:buscar_producto_pedido"  # las sugerencias
URL_AGREGAR = "pedidos:agregar_producto_pedido"  # elegir una sugerencia
URL_CONFIRMAR = "pedidos:confirmar_pedido"  # "Aceptar" de los productos
URL_VOLVER = "pedidos:volver_pedido"  # volver a los productos con todo lo cargado
URL_CANCELAR = "pedidos:cancelar_pedido"  # "Cancelar" de los productos: la pregunta
URL_APLICAR = "pedidos:aplicar_pedido"  # "Confirmar"

AHORA = en_hora(20, 10)
SIN_ACCESO = "no tiene acceso para realizar pedidos."
PROVEEDOR_INEXISTENTE = "el proveedor no existe."
PRODUCTO_INEXISTENTE = "el producto no existe."
CATALOGO_CAMBIO = "el catálogo del proveedor cambió: revise el pedido."
EXITO = "pedido ped-00000001 realizado con éxito."
FALLA_CORREO = "no se pudo enviar el correo al proveedor. intente nuevamente."
PREGUNTA_CANCELAR = (
    "¿está seguro de que quiere cancelar el pedido? se perderán los productos cargados."
)
VENTANA_PRODUCTOS = "proveedor seleccionado: distribuidora pérez s.r.l."

TODAS = [URL_NUEVO, URL_PRODUCTOS, URL_BUSCAR, URL_AGREGAR, URL_CONFIRMAR, URL_VOLVER]
TODAS += [URL_CANCELAR, URL_APLICAR]

MARTILLO = ("martillo carpintero", "mar001", "stanley", "stht", "mediano", "$ 9.500,00")
CLAVOS = ("caja de clavos 2 pulgadas", "clv001", "stanley", "stht", "mediano", "$ 1.200,00")


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def texto(respuesta):
    return visible(pagina(respuesta))


def pedido(cliente, url, datos=None):
    """Un pedido de HTMX: GET para abrir la ventana o buscar, POST para lo demás."""
    if url in (URL_NUEVO, URL_BUSCAR):
        return cliente.get(reverse(url), datos or {}, HTTP_HX_REQUEST="true")
    return cliente.post(reverse(url), datos or {}, HTTP_HX_REQUEST="true")


def datos(proveedor, productos=(), precios=False, **extra):
    """
    Lo que envían las ventanas: el proveedor, las filas del catálogo de la
    tabla con sus cantidades (en el orden de la tabla) y, desde la
    confirmación, el precio mostrado de cada fila.
    """
    enviados = {
        "proveedor": proveedor.pk,
        "filas": [fila.pk for fila, _ in productos],
        "cantidades": [cantidad for _, cantidad in productos],
    }
    if precios:
        enviados["precios"] = [str(fila.precio_compra) for fila, _ in productos]
    enviados.update(extra)
    return enviados


def ocultos(respuesta):
    """Los campos ocultos de la respuesta (sin el CSRF), como listas por nombre."""
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)"', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


def filas(respuesta):
    """
    Las filas de la tabla de productos: nombre, código, marca, modelo, tamaño,
    precio y la cantidad escrita.
    """
    resultado = []
    for fila in re.findall(
        r"<tr\b[^>]*>(?:(?!</tr>).)*name=\"cantidades\".*?</tr>", pagina(respuesta), re.S
    ):
        celdas = [visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)]
        cantidad = re.search(r'name="cantidades"[^>]*value="([^"]*)"', fila)
        resultado.append(tuple(celdas[:6]) + (html.unescape(cantidad.group(1)),))
    return resultado


def fila_de(respuesta, codigo):
    """La fila de la tabla del producto con ese código del sistema."""
    return next(
        f
        for f in re.findall(r"<tr\b.*?</tr>", pagina(respuesta), re.S)
        if f">{codigo.lower()}<" in f.replace(" ", "")
    )


def sugeridos(respuesta):
    return [
        visible(boton)
        for boton in re.findall(
            r'<button\b[^>]*class="sugerencia-item".*?</button>', pagina(respuesta), re.S
        )
    ]


def fila_sugerida(respuesta):
    """La fila del catálogo que agrega la primera sugerencia."""
    return re.search(r'"fila":\s*"(\d+)"', respuesta.content.decode()).group(1)


def boton(fragmento, rotulo):
    """La etiqueta de apertura del botón con ese rótulo, o None."""
    for encontrado in re.finditer(r"(<button\b[^>]*>)(.*?)</button>", fragmento, re.S):
        if visible(encontrado.group(2)) == rotulo:
            return encontrado.group(1)
    return None


def es_aviso(respuesta, mensaje):
    """La ventana de aviso, que solo informa y se cierra."""
    return mensaje in texto(respuesta) and "<form" not in pagina(respuesta)


def nada_registrado():
    return Pedido.objects.count() == 0 and ItemPedido.objects.count() == 0


def sesion(usuario):
    navegador = Client()
    navegador.force_login(usuario)
    return navegador


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario_empleado(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def empleado(usuario_empleado):
    """El empleado: tiene los tres permisos de pedidos."""
    return sesion(usuario_empleado)


@pytest.fixture
def cajero(db):
    """Un rol con los permisos del empleado, menos el de realizar pedidos."""
    rol = rol_sin_permiso("pedidos.realizar_pedido")
    return sesion(crear_usuario(roles=[rol], correo_usuario="cajero@gama.com"))


@pytest.fixture
def envio(settings):
    """El correo de las pruebas: en memoria, con las fallas que se le pidan."""
    EnvioQueFallaPara.FALLAN = set()
    settings.EMAIL_BACKEND = f"{EnvioQueFallaPara.__module__}.EnvioQueFallaPara"
    return EnvioQueFallaPara


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def lista(catalogos):
    """Pérez, con 20 martillos (LT-01) y 20 cajas de clavos (LT-02), en ese orden."""
    filas_del_catalogo = catalogos["filas"]
    return [(filas_del_catalogo["LT-01"], "20"), (filas_del_catalogo["LT-02"], "20")]


# ############################################################################
# 4. LO QUE SE CONTROLA EN TODAS LAS VENTANAS — D-1011
# ############################################################################


class TestElAcceso:
    @pytest.mark.parametrize("url", TODAS)
    def test_sin_el_permiso(self, cajero, catalogos, lista, envio, anuncios, url):
        """[CP-1875] paso 2"""
        enviados = datos(catalogos["perez"], lista, precios=True, busqueda="mar")
        enviados["fila"] = catalogos["filas"]["LT-01"].pk

        assert SIN_ACCESO in texto(pedido(cajero, url, enviados))
        assert nada_registrado()
        assert mail.outbox == [] and anuncios == []

    @pytest.mark.parametrize("url", TODAS)
    def test_sin_sesion(self, catalogos, lista, url):
        """[CP-1875] paso 1"""
        respuesta = pedido(Client(), url, datos(catalogos["perez"], lista, precios=True))

        assert respuesta.url.startswith(reverse("usuarios:login"))
        assert nada_registrado()


class TestElBotonDeLaPantalla:
    def test_crear_pedido_no_cambia_la_direccion(self, empleado, catalogos):
        """[CP-1876]"""
        contenido = pagina(empleado.get(reverse(URL_PEDIDOS)))

        formulario = re.search(r'<form\b[^>]*id="form-filtros".*?</form>', contenido, re.S)
        assert formulario, "la pantalla no tiene el formulario de la búsqueda"
        adentro = formulario.group(0).split(">", 1)[1]
        crear = boton(adentro, "crear pedido")
        assert crear, "falta el botón Crear pedido dentro del formulario"
        assert f'hx-get="{reverse(URL_NUEVO)}"' in crear
        assert 'hx-target="#modal-contenedor"' in crear
        # Todo lo que pide algo dentro del formulario dice que no cambia la dirección.
        for elemento in re.findall(r"<[a-z]+\b[^>]*\bhx-(?:get|post)=[^>]*>", adentro):
            assert 'hx-push-url="false"' in elemento, elemento


# ############################################################################
# 5. LA VENTANA "CREAR PEDIDO" — CU-101 pasos 1 a 4, CO-113, CO-114, D-1011
# ############################################################################


class TestLaVentanaCrearPedido:
    def test_la_ventana(self, empleado, catalogos):
        """[CP-1877]"""
        # Creado al final: por el orden del alta quedaría último; por nombre, primero.
        bulonera = Proveedor.crear("Bulonera Norte", "ventas@bulonera.com", "", "")
        guardar_catalogo(bulonera, [("BN-1", "Martillo carpintero", "MAR001", "9700.00")])

        respuesta = pedido(empleado, URL_NUEVO)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "crear pedido" in visto
        assert "seleccione el proveedor" in visto
        desplegable = re.search(r'<select\b[^>]*name="proveedor".*?</select>', contenido, re.S)
        assert desplegable, "falta el desplegable de los proveedores"
        opciones = [
            (valor, visible(rotulo))
            for valor, rotulo in re.findall(
                r'<option value="([^"]*)"[^>]*>(.*?)</option>', desplegable.group(0), re.S
            )
        ]
        # Solo los activos con filas para pedir, por nombre: no Aguirre (sin
        # catálogo), ni Sosa (sin filas para pedir), ni Gómez (dado de baja).
        assert opciones == [
            ("", "elegí un proveedor..."),
            (str(bulonera.pk), "bulonera norte"),
            (str(catalogos["perez"].pk), "distribuidora pérez s.r.l."),
            (str(catalogos["lopez"].pk), "lópez herramientas"),
        ]
        assert f'hx-post="{reverse(URL_PRODUCTOS)}"' in contenido
        assert boton(contenido, "aceptar")
        assert 'onclick="cerrarmodal()"' in boton(contenido, "cancelar")
        assert nada_registrado()

    def test_sin_proveedores_para_pedir(self, empleado, productos):
        """[CP-1878]"""
        Proveedor.crear("Aguirre Hnos.", "ventas@aguirre.com", "", "")
        sosa = Proveedor.crear("Sosa Herramientas", "ventas@sosa.com", "", "")
        guardar_catalogo(sosa, [("S-1", "Pincel 2 pulgadas", "", "300.00")])

        respuesta = pedido(empleado, URL_NUEVO)

        assert "no hay proveedores con productos para pedir." in texto(respuesta)
        assert "aguirre" not in texto(respuesta) and "sosa" not in texto(respuesta)

    def test_aceptar_sin_proveedor(self, empleado, catalogos):
        """[CP-1879] paso 1"""
        respuesta = pedido(empleado, URL_PRODUCTOS, {"proveedor": ""})

        assert "debe seleccionar un proveedor." in texto(respuesta)
        assert "seleccione el proveedor" in texto(respuesta)
        assert nada_registrado()

    @pytest.mark.parametrize("otro", ["gomez", "aguirre", "inexistente", "texto"])
    def test_un_proveedor_que_no_sirve(self, empleado, catalogos, otro):
        """[CP-1879] pasos 2 y 3"""
        valor = {"inexistente": 9999, "texto": "pérez"}.get(otro) or catalogos[otro].pk

        respuesta = pedido(empleado, URL_PRODUCTOS, {"proveedor": valor})

        assert PROVEEDOR_INEXISTENTE in texto(respuesta)
        assert VENTANA_PRODUCTOS not in texto(respuesta)


# ############################################################################
# 6. LA VENTANA "AGREGAR PRODUCTOS" — CU-101 pasos 4 a 6, CO-115, D-1012
# ############################################################################


class TestAgregarProductos:
    def test_la_ventana(self, empleado, catalogos):
        """[CP-1880]"""
        respuesta = pedido(empleado, URL_PRODUCTOS, {"proveedor": catalogos["perez"].pk})
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "agregar productos" in visto
        assert VENTANA_PRODUCTOS in visto
        assert f'hx-get="{reverse(URL_BUSCAR)}"' in contenido
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        assert [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)] == [
            "nombre",
            "código prod.",
            "marca",
            "modelo",
            "tamaño",
            "precio c.",
            "cantidad a pedir",
            "",
        ]
        assert "todavía no se agregó ningún producto." in visto
        assert "0 productos seleccionados" in visto
        assert ocultos(respuesta)["proveedor"] == [str(catalogos["perez"].pk)]
        assert f'hx-post="{reverse(URL_CONFIRMAR)}"' in contenido
        assert boton(contenido, "aceptar")
        assert f'hx-post="{reverse(URL_CANCELAR)}"' in boton(contenido, "cancelar")
        assert nada_registrado()

    @pytest.mark.parametrize(
        "busqueda, esperados",
        [
            ("mar", ["martillo carpintero – mar001"]),
            ("clv001", ["caja de clavos 2 pulgadas – clv001"]),
            # "pin" también está en "carpintero": el martillo sí se sugiere.
            ("pin", ["martillo carpintero – mar001"]),
            ("pincel", []),
            ("tornillos", []),
        ],
    )
    def test_las_sugerencias(self, empleado, catalogos, busqueda, esperados):
        """[CP-1881] pasos 1 a 5"""
        respuesta = pedido(
            empleado, URL_BUSCAR, {"busqueda": busqueda, "proveedor": catalogos["perez"].pk}
        )

        # Solo las filas de Pérez que se pueden pedir: no LH-9 (de López), ni
        # LT-03 (precio 0, PIN001), ni LT-04 (sin vincular), ni LT-05 (dado de baja).
        assert sugeridos(respuesta) == esperados
        if not esperados:
            assert "no se encontraron productos que coincidan con la búsqueda." in texto(respuesta)

    def test_cada_sugerencia_agrega_su_fila(self, empleado, catalogos):
        """[CP-1881] paso 1"""
        respuesta = pedido(
            empleado, URL_BUSCAR, {"busqueda": "mar", "proveedor": catalogos["perez"].pk}
        )

        sugerencia = re.search(r'<button\b[^>]*class="sugerencia-item"[^>]*>', pagina(respuesta))
        assert f'hx-post="{reverse(URL_AGREGAR)}"' in sugerencia.group(0)
        assert fila_sugerida(respuesta) == str(catalogos["filas"]["LT-01"].pk)

    @pytest.mark.parametrize(
        "busqueda, mensaje",
        [
            ("", "escriba el nombre o el código del producto."),
            ("   ", "escriba el nombre o el código del producto."),
            ("xyz", "no se encontraron productos que coincidan con la búsqueda."),
        ],
    )
    def test_sin_texto_o_sin_coincidencias(self, empleado, catalogos, busqueda, mensaje):
        """[CP-1881] pasos 6 y 7"""
        respuesta = pedido(
            empleado, URL_BUSCAR, {"busqueda": busqueda, "proveedor": catalogos["perez"].pk}
        )

        assert sugeridos(respuesta) == []
        assert mensaje in texto(respuesta)

    def test_hasta_diez_por_nombre(self, empleado, catalogos):
        """[CP-1881] paso 8"""
        martillo = catalogos["martillo"]
        catalogo = catalogos["perez"].catalogo
        for numero in range(12, 0, -1):
            ProductoEmpaquetado.crear(
                nombre=f"Tornillo {numero:02d}",
                cod_producto=f"TRN{numero:03d}",
                marca=martillo.marca,
                modelo=martillo.modelo,
                categoria=martillo.categoria,
                tamano=martillo.tamano,
                tipo_medicion="Unidades",
                precio_compra=Decimal("1000.00"),
                es_fraccionable=False,
                es_expirable=False,
                cant_paquete=Decimal("1"),
                cant_reposicion=20,
                cant_stock=Decimal("0"),
                umbral_minimo=5,
            )
            ItemCatalogoPrecios.objects.create(
                catalogo=catalogo,
                cod_prod_prov=f"LT-1{numero:02d}",
                nombre_producto=f"Tornillo {numero:02d}",
                cod_producto=f"TRN{numero:03d}",
                precio_compra=Decimal("50.00"),
            )

        respuesta = pedido(
            empleado, URL_BUSCAR, {"busqueda": "tornillo", "proveedor": catalogos["perez"].pk}
        )

        assert sugeridos(respuesta) == [f"tornillo {n:02d} – trn{n:03d}" for n in range(1, 11)]

    def test_agregar_a_la_tabla(self, empleado, catalogos):
        """[CP-1882] paso 1"""
        enviados = datos(catalogos["perez"], fila=catalogos["filas"]["LT-01"].pk)

        respuesta = pedido(empleado, URL_AGREGAR, enviados)
        contenido = pagina(respuesta)

        assert filas(respuesta) == [MARTILLO + ("1",)]
        campo = re.search(r'<input\b[^>]*name="cantidades"[^>]*>', contenido).group(0)
        assert 'type="number"' in campo
        assert 'min="1"' in campo and 'max="100000"' in campo and 'step="1"' in campo
        assert ocultos(respuesta)["filas"] == [str(catalogos["filas"]["LT-01"].pk)]
        assert re.search(
            r'<button\b[^>]*aria-label="quitar martillo carpintero de la lista"', contenido
        )
        assert "1 producto seleccionado" in texto(respuesta)
        # Al agregar no se controlan las cantidades: ningún mensaje de error.
        assert "modal-error" not in contenido
        assert nada_registrado()

    def test_agregar_otro_conserva_lo_escrito(self, empleado, catalogos):
        """[CP-1882] paso 2"""
        filas_del_catalogo = catalogos["filas"]
        enviados = datos(
            catalogos["perez"],
            [(filas_del_catalogo["LT-01"], "20")],
            fila=filas_del_catalogo["LT-02"].pk,
        )

        respuesta = pedido(empleado, URL_AGREGAR, enviados)

        assert filas(respuesta) == [MARTILLO + ("20",), CLAVOS + ("1",)]
        assert "2 productos seleccionados" in texto(respuesta)
        assert "modal-error" not in pagina(respuesta)

    def test_agregar_no_controla_las_cantidades(self, empleado, catalogos):
        """[CP-1882] paso 5"""
        filas_del_catalogo = catalogos["filas"]
        enviados = datos(
            catalogos["perez"],
            [(filas_del_catalogo["LT-01"], "")],
            fila=filas_del_catalogo["LT-02"].pk,
        )

        respuesta = pedido(empleado, URL_AGREGAR, enviados)

        assert filas(respuesta) == [MARTILLO + ("",), CLAVOS + ("1",)]
        assert "modal-error" not in pagina(respuesta)
        assert "la cantidad es obligatoria." not in texto(respuesta)

    def test_una_fila_repetida(self, empleado, catalogos):
        """[CP-1882] paso 3"""
        filas_del_catalogo = catalogos["filas"]
        enviados = datos(
            catalogos["perez"],
            [(filas_del_catalogo["LT-01"], "20")],
            fila=filas_del_catalogo["LT-01"].pk,
        )

        respuesta = pedido(empleado, URL_AGREGAR, enviados)

        assert "el producto ya está en la lista." in texto(respuesta)
        assert filas(respuesta) == [MARTILLO + ("20",)]

    @pytest.mark.parametrize("otra", ["LH-9", "LT-04", "LT-03", "LT-05", "inexistente", "texto"])
    def test_una_fila_que_no_sirve(self, empleado, catalogos, otra):
        """[CP-1882] paso 4"""
        filas_del_catalogo = catalogos["filas"]
        valor = {"inexistente": 9999, "texto": "MAR001"}.get(otra) or filas_del_catalogo[otra].pk
        enviados = datos(catalogos["perez"], [(filas_del_catalogo["LT-01"], "20")], fila=valor)

        respuesta = pedido(empleado, URL_AGREGAR, enviados)

        assert PRODUCTO_INEXISTENTE in texto(respuesta)
        assert filas(respuesta) == [MARTILLO + ("20",)]

    def test_aceptar_sin_productos(self, empleado, catalogos):
        """[CP-1883] paso 1"""
        respuesta = pedido(empleado, URL_CONFIRMAR, datos(catalogos["perez"]))

        assert "debe ingresar la cantidad de al menos un producto." in texto(respuesta)
        assert VENTANA_PRODUCTOS in texto(respuesta)
        assert nada_registrado()

    @pytest.mark.parametrize(
        "cantidad, mensaje",
        [
            ("", "la cantidad es obligatoria."),
            ("2,5", "la cantidad debe ser un número entero."),
            ("diez", "la cantidad debe ser un número entero."),
            ("0", "la cantidad debe ser al menos 1."),
            ("100001", "la cantidad no puede superar 100.000."),
        ],
    )
    def test_una_cantidad_invalida(self, empleado, catalogos, cantidad, mensaje):
        """[CP-1883] pasos 2 y 3"""
        filas_del_catalogo = catalogos["filas"]
        enviados = datos(
            catalogos["perez"],
            [(filas_del_catalogo["LT-01"], "20"), (filas_del_catalogo["LT-02"], cantidad)],
        )

        respuesta = pedido(empleado, URL_CONFIRMAR, enviados)

        # El error va en la fila del producto, no en la del otro; la ventana
        # conserva el proveedor, las filas y lo escrito.
        assert mensaje in visible(fila_de(respuesta, "CLV001"))
        assert mensaje not in visible(fila_de(respuesta, "MAR001"))
        assert filas(respuesta) == [MARTILLO + ("20",), CLAVOS + (cantidad,)]
        assert ocultos(respuesta)["proveedor"] == [str(catalogos["perez"].pk)]
        assert "¿está seguro" not in texto(respuesta)
        assert nada_registrado()

    @pytest.mark.parametrize("cantidad", ["1", "100000"])
    def test_las_cantidades_limite(self, empleado, catalogos, cantidad):
        """[CP-1883] límites"""
        enviados = datos(catalogos["perez"], [(catalogos["filas"]["LT-01"], cantidad)])

        assert "¿está seguro" in texto(pedido(empleado, URL_CONFIRMAR, enviados))


# ############################################################################
# 7. LA CONFIRMACIÓN Y CANCELAR — CU-101 paso 5, D-1013, D-1015
# ############################################################################


class TestLaConfirmacion:
    def test_la_ventana(self, empleado, catalogos, lista, envio, anuncios):
        """[CP-1884]"""
        respuesta = pedido(empleado, URL_CONFIRMAR, datos(catalogos["perez"], lista))
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert (
            "¿está seguro de que quiere realizar el pedido a distribuidora pérez s.r.l.?" in visto
        )
        assert "martillo carpintero (mar001): 20 × $ 9.500,00 = $ 190.000,00" in visto
        assert "caja de clavos 2 pulgadas (clv001): 20 × $ 1.200,00 = $ 24.000,00" in visto
        assert visto.index("(mar001)") < visto.index("(clv001)")
        assert "total: $ 214.000,00" in visto
        assert ocultos(respuesta) == {
            "proveedor": [str(catalogos["perez"].pk)],
            "filas": [str(catalogos["filas"]["LT-01"].pk), str(catalogos["filas"]["LT-02"].pk)],
            "cantidades": ["20", "20"],
            "precios": ["9500.00", "1200.00"],
        }
        assert f'hx-post="{reverse(URL_APLICAR)}"' in contenido
        assert boton(contenido, "confirmar")
        assert f'hx-post="{reverse(URL_VOLVER)}"' in boton(contenido, "cancelar")
        assert nada_registrado()
        assert mail.outbox == [] and anuncios == []

    def test_cancelar_vuelve_con_todo(self, empleado, catalogos, lista):
        """[CP-1885]"""
        respuesta = pedido(empleado, URL_VOLVER, datos(catalogos["perez"], lista, precios=True))

        assert VENTANA_PRODUCTOS in texto(respuesta)
        assert filas(respuesta) == [MARTILLO + ("20",), CLAVOS + ("20",)]
        assert ocultos(respuesta)["proveedor"] == [str(catalogos["perez"].pk)]
        assert "¿está seguro" not in texto(respuesta)
        assert nada_registrado()


class TestCancelarElPedido:
    def test_cancelar_y_la_x_preguntan(self, empleado, catalogos):
        """[CP-1886] paso 1"""
        contenido = pagina(pedido(empleado, URL_PRODUCTOS, {"proveedor": catalogos["perez"].pk}))

        # "Cancelar" y la X de la ventana piden la pregunta.
        assert contenido.count(f'hx-post="{reverse(URL_CANCELAR)}"') == 2
        assert 'onclick="cerrarmodal()"' not in contenido

    def test_la_pregunta(self, empleado, catalogos):
        """[CP-1886] pasos 1 y 3"""
        enviados = datos(catalogos["perez"], [(catalogos["filas"]["LT-01"], "20")])

        respuesta = pedido(empleado, URL_CANCELAR, enviados)
        contenido = pagina(respuesta)

        assert PREGUNTA_CANCELAR in texto(respuesta)
        assert 'onclick="cerrarmodal()"' in boton(contenido, "aceptar")
        assert f'hx-post="{reverse(URL_VOLVER)}"' in boton(contenido, "cancelar")
        assert ocultos(respuesta) == {
            "proveedor": [str(catalogos["perez"].pk)],
            "filas": [str(catalogos["filas"]["LT-01"].pk)],
            "cantidades": ["20"],
        }
        assert nada_registrado()

    def test_cancelar_la_pregunta_vuelve_con_todo(self, empleado, catalogos):
        """[CP-1886] paso 2"""
        enviados = datos(catalogos["perez"], [(catalogos["filas"]["LT-01"], "20")])

        respuesta = pedido(empleado, URL_VOLVER, ocultos(pedido(empleado, URL_CANCELAR, enviados)))

        assert VENTANA_PRODUCTOS in texto(respuesta)
        assert filas(respuesta) == [MARTILLO + ("20",)]
        assert nada_registrado()


# ############################################################################
# 8. EL REGISTRO — CU-101 pasos 7 a 9 y excepción 8, D-1008, D-1014
# ############################################################################


class TestElRegistro:
    def test_confirmar_registra_el_pedido(
        self, empleado, usuario_empleado, catalogos, lista, envio, anuncios
    ):
        """[CP-1887]"""
        # La sesión se inicia a la misma hora: con la hora real, habría vencido
        # por inactividad antes de las 10:00 del 20/11/2026.
        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            respuesta = pedido(
                empleado, URL_APLICAR, datos(catalogos["perez"], lista, precios=True)
            )
            pantalla = empleado.get(reverse(URL_PEDIDOS))

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_PEDIDOS)
        assert EXITO in texto(pantalla)
        nuevo = Pedido.objects.get()
        assert (nuevo.cod_pedido, nuevo.estado_pedido, nuevo.usuario, nuevo.proveedor) == (
            "PED-00000001",
            "Pendiente",
            usuario_empleado,
            catalogos["perez"],
        )
        assert "ped-00000001" in texto(pantalla)
        assert anuncios == [
            {
                "usuario": usuario_empleado,
                "operacion": "Pedido de mercancía",
                "detalle": "PED-00000001 a Distribuidora Pérez S.R.L.: 2 productos",
                "exito": True,
                "error": None,
            }
        ]
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]

    def test_el_precio_cambio_antes_de_confirmar(self, empleado, catalogos, lista, envio):
        """[CP-1888] paso 1"""
        enviados = datos(catalogos["perez"], lista, precios=True)
        ItemCatalogoPrecios.objects.filter(pk=catalogos["filas"]["LT-01"].pk).update(
            precio_compra=Decimal("9900.00")
        )

        respuesta = pedido(empleado, URL_APLICAR, enviados)

        assert CATALOGO_CAMBIO in texto(respuesta)
        assert VENTANA_PRODUCTOS in texto(respuesta)
        assert filas(respuesta) == [MARTILLO[:5] + ("$ 9.900,00", "20"), CLAVOS + ("20",)]
        assert nada_registrado()
        assert mail.outbox == []

    def test_una_fila_se_desvinculo_antes_de_confirmar(self, empleado, catalogos, lista, envio):
        """[CP-1888] paso 2"""
        enviados = datos(catalogos["perez"], lista, precios=True)
        ItemCatalogoPrecios.objects.filter(pk=catalogos["filas"]["LT-02"].pk).update(
            cod_producto=""
        )

        respuesta = pedido(empleado, URL_APLICAR, enviados)

        assert CATALOGO_CAMBIO in texto(respuesta)
        assert filas(respuesta) == [MARTILLO + ("20",)]
        assert nada_registrado()
        assert mail.outbox == []

    def test_el_registro_rechaza_despues_del_control(self, empleado, catalogos, lista, envio):
        """[CP-1888] paso 3"""
        # Lo enviado pasa el control, pero el catálogo cambia mientras se registra.
        cambio = ValidationError("El catálogo del proveedor cambió: revise el pedido.")
        with patch.object(Pedido, "realizar", side_effect=cambio):
            respuesta = pedido(
                empleado, URL_APLICAR, datos(catalogos["perez"], lista, precios=True)
            )

        assert CATALOGO_CAMBIO in texto(respuesta)
        assert VENTANA_PRODUCTOS in texto(respuesta)
        assert filas(respuesta) == [MARTILLO + ("20",), CLAVOS + ("20",)]
        assert nada_registrado()
        assert mail.outbox == []

    def test_si_el_correo_falla(
        self, empleado, usuario_empleado, catalogos, lista, envio, anuncios
    ):
        """[CP-1889]"""
        envio.FALLAN = {"ventas@perez.com.ar"}
        # La sesión se inicia a la misma hora: con la hora real, habría vencido
        # por inactividad antes de las 10:00 del 20/11/2026.
        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            respuesta = pedido(
                empleado, URL_APLICAR, datos(catalogos["perez"], lista, precios=True)
            )
            pantalla = empleado.get(reverse(URL_PEDIDOS))

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_PEDIDOS)
        assert FALLA_CORREO in texto(pantalla)
        assert nada_registrado()
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (usuario_empleado, "Pedido de mercancía", False)
        ]


class TestDatosAlterados:
    def test_una_fila_de_otro_proveedor(self, empleado, catalogos, envio):
        """[CP-1890] paso 1"""
        enviados = datos(catalogos["perez"], [(catalogos["filas"]["LH-9"], "20")], precios=True)

        assert CATALOGO_CAMBIO in texto(pedido(empleado, URL_APLICAR, enviados))
        assert nada_registrado()
        assert mail.outbox == []

    def test_otro_precio_mostrado(self, empleado, catalogos, envio):
        """[CP-1890] paso 2"""
        enviados = datos(catalogos["perez"], [(catalogos["filas"]["LT-01"], "20")])
        enviados["precios"] = ["1.00"]

        assert CATALOGO_CAMBIO in texto(pedido(empleado, URL_APLICAR, enviados))
        assert nada_registrado()
        assert mail.outbox == []

    def test_un_proveedor_dado_de_baja(self, empleado, catalogos, envio):
        """[CP-1890] paso 3"""
        enviados = datos(catalogos["gomez"], [(catalogos["filas"]["G-1"], "20")], precios=True)

        assert es_aviso(pedido(empleado, URL_APLICAR, enviados), PROVEEDOR_INEXISTENTE)
        assert nada_registrado()
        assert mail.outbox == []

    def test_aceptar_con_una_fila_de_otro_proveedor(self, empleado, catalogos):
        """[CP-1890] paso 4"""
        enviados = datos(catalogos["perez"], [(catalogos["filas"]["LH-9"], "20")])

        respuesta = pedido(empleado, URL_CONFIRMAR, enviados)

        assert CATALOGO_CAMBIO in texto(respuesta)
        assert "¿está seguro" not in texto(respuesta)
        assert nada_registrado()

    def test_aceptar_con_una_fila_repetida(self, empleado, catalogos):
        """[CP-1890] paso 5"""
        martillo = catalogos["filas"]["LT-01"]
        enviados = datos(catalogos["perez"], [(martillo, "20"), (martillo, "7")])

        respuesta = pedido(empleado, URL_CONFIRMAR, enviados)
        visto = texto(respuesta)

        assert visto.count("martillo carpintero (mar001)") == 1
        assert "martillo carpintero (mar001): 20 ×" in visto
        assert ocultos(respuesta)["filas"] == [str(martillo.pk)]
        assert ocultos(respuesta)["cantidades"] == ["20"]
        assert nada_registrado()


# ############################################################################
# 9. EL RECORRIDO COMPLETO DE CU-101
# ############################################################################


class TestElRecorrido:
    def test_crear_un_pedido_de_principio_a_fin(
        self, empleado, usuario_empleado, catalogos, envio, anuncios
    ):
        """[CP-1891]"""
        # La sesión se inicia a la misma hora: con la hora real, habría vencido
        # por inactividad antes de las 10:00 del 20/11/2026.
        with freeze_time(AHORA):
            empleado.force_login(usuario_empleado)
            # 1. "Crear pedido", elegir a Pérez y aceptar.
            pantalla = pagina(empleado.get(reverse(URL_PEDIDOS)))
            abrir = re.search(r'hx-get="([^"]+)"', boton(pantalla, "crear pedido")).group(1)
            ventana = pagina(empleado.get(abrir, HTTP_HX_REQUEST="true"))
            perez = re.search(
                r'<option value="(\d+)"[^>]*>\s*distribuidora pérez s.r.l.\s*</option>', ventana
            ).group(1)
            productos = pedido(empleado, URL_PRODUCTOS, {"proveedor": perez})
            assert VENTANA_PRODUCTOS in texto(productos)
            proveedor = ocultos(productos)["proveedor"]

            # 2. Buscar y agregar el martillo y los clavos, con 20 de cada uno; aceptar.
            sugerencias = pedido(
                empleado, URL_BUSCAR, {"busqueda": "martillo", "proveedor": proveedor}
            )
            tabla = pedido(
                empleado,
                URL_AGREGAR,
                {"proveedor": proveedor, "fila": fila_sugerida(sugerencias)},
            )
            sugerencias = pedido(empleado, URL_BUSCAR, {"busqueda": "clv", "proveedor": proveedor})
            tabla = pedido(
                empleado,
                URL_AGREGAR,
                {
                    "proveedor": proveedor,
                    "filas": ocultos(tabla)["filas"],
                    "cantidades": ["20"],
                    "fila": fila_sugerida(sugerencias),
                },
            )
            assert filas(tabla) == [MARTILLO + ("20",), CLAVOS + ("1",)]
            confirmacion = pedido(
                empleado,
                URL_CONFIRMAR,
                {
                    "proveedor": proveedor,
                    "filas": ocultos(tabla)["filas"],
                    "cantidades": ["20", "20"],
                },
            )
            assert "total: $ 214.000,00" in texto(confirmacion)

            # 3. Confirmar.
            respuesta = pedido(empleado, URL_APLICAR, ocultos(confirmacion))
            lista_de_pedidos = empleado.get(respuesta.headers["HX-Redirect"])

        assert EXITO in texto(lista_de_pedidos)
        assert "ped-00000001" in texto(lista_de_pedidos)
        nuevo = Pedido.objects.get()
        assert (nuevo.estado_pedido, nuevo.usuario, nuevo.fecha_hora_creacion) == (
            "Pendiente",
            usuario_empleado,
            AHORA,
        )
        assert [
            (i.producto.cod_producto, i.cantidad, i.precio_total_compra)
            for i in nuevo.items.order_by("pk")
        ] == [
            ("MAR001", 20, Decimal("190000.00")),
            ("CLV001", 20, Decimal("24000.00")),
        ]
        assert [a["operacion"] for a in anuncios] == ["Pedido de mercancía"]
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]
        assert correo.subject == "Pedido de mercancía PED-00000001"
