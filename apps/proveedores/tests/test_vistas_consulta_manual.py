"""
Pruebas de la consulta de disponibilidad manual: las ventanas para elegir los
proveedores y los productos, la confirmación, el registro de la consulta, los
correos a los proveedores (en segundo plano) y sus fallas (CU-32, CO-37 a
CO-41 y sus DSD, RF-07, RF-20) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda registrado, los correos que salen y lo que se anuncia.
Las tareas de Celery se ejecutan en el momento (configuración de pruebas); la
de los correos se lanza al terminar de guardar la consulta, así que las
pruebas ejecutan esos pedidos pendientes con django_capture_on_commit_callbacks.

Fuentes: CU-32, CO-37 a CO-41 y sus DSD, RF-07, RF-20, DEP-02 y las decisiones
del autor D-885 a D-899.

Los permisos no se simulan: el gerente tiene el permiso de realizar consultas;
el empleado, no. Los productos se crean con las operaciones del inventario y
los proveedores con las de su modelo.
"""

import hashlib
import html
import logging
import re
from decimal import Decimal
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.mail.backends.locmem import EmailBackend
from django.db import DatabaseError, transaction
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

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
from apps.proveedores.models import Consulta, ItemConsulta, Proveedor, RespuestaProveedor
from apps.proveedores.servicios import producto_en_consulta_pendiente
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import en_hora
from .test_models import en_otra_conexion

URL_CONSULTAS = "proveedores:consultas"
URL_NUEVA = "proveedores:nueva_consulta"  # el modal de los proveedores
URL_PRODUCTOS = "proveedores:productos_consulta"  # "Aceptar" de los proveedores
URL_BUSCAR = "proveedores:buscar_producto_consulta"  # las sugerencias
URL_AGREGAR = "proveedores:agregar_producto_consulta"  # elegir una sugerencia
URL_CONFIRMAR = "proveedores:confirmar_consulta"  # "Aceptar" de los productos
URL_VOLVER = "proveedores:volver_consulta"  # "Cancelar" de la confirmación
URL_APLICAR = "proveedores:aplicar_consulta"  # "Confirmar"

DIRECCION = "http://gama.prueba"
AHORA = en_hora(15, 10, 30)
SIN_ACCESO = "no tiene acceso para realizar consultas de disponibilidad."
PROVEEDOR_INEXISTENTE = "el proveedor no existe."
PRODUCTO_INEXISTENTE = "el producto no existe."
EXITO = (
    "Consulta CON-00000001 realizada con éxito. Los correos a los proveedores se están " "enviando."
)
ENLACE = re.compile(rf"{re.escape(DIRECCION)}/proveedores/responder/([^/\s]+)/")


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def huella(codigo):
    return hashlib.sha256(codigo.encode()).hexdigest()


def pedido(cliente, url, datos=None):
    """Un pedido de HTMX: GET para abrir o buscar, POST para lo demás."""
    if url in (URL_NUEVA, URL_BUSCAR):
        return cliente.get(reverse(url), datos or {}, HTTP_HX_REQUEST="true")
    return cliente.post(reverse(url), datos or {}, HTTP_HX_REQUEST="true")


def datos(proveedores, productos=(), mensaje="Necesitamos reponer stock.", **extra):
    """
    Lo que envían las ventanas: los proveedores elegidos, los productos de la
    lista con sus cantidades (en el orden de la lista) y el mensaje.
    """
    enviados = {
        "proveedores": [p.pk for p in proveedores],
        "productos": [producto.pk for producto, _ in productos],
        "cantidades": [cantidad for _, cantidad in productos],
        "mensaje": mensaje,
    }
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
    """Las filas de la lista de productos: (nombre, código, cantidad escrita)."""
    resultado = []
    for fila in re.findall(
        r"<tr\b[^>]*>(?:(?!</tr>).)*name=\"cantidades\".*?</tr>", pagina(respuesta), re.S
    ):
        celdas = [visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)]
        cantidad = re.search(r'name="cantidades"[^>]*value="([^"]*)"', fila)
        resultado.append((celdas[0], celdas[1], html.unescape(cantidad.group(1))))
    return resultado


def fila_de(respuesta, codigo):
    """La fila de la lista del producto con ese código."""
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


def es_aviso(respuesta, mensaje):
    """La ventana de aviso, que solo informa y se cierra."""
    contenido = pagina(respuesta)
    return mensaje in texto(respuesta) and "<form" not in contenido


def nada_registrado():
    return (
        Consulta.objects.count(),
        RespuestaProveedor.objects.count(),
        ItemConsulta.objects.count(),
    ) == (0, 0, 0)


def aplicar(cliente, enviados):
    """
    "Confirmar" de la confirmación. La tarea de los correos queda pendiente
    hasta que termine de guardarse la consulta: cada prueba decide si la
    ejecuta (django_capture_on_commit_callbacks).
    """
    return cliente.post(reverse(URL_APLICAR), enviados, HTTP_HX_REQUEST="true")


def correos_a(direccion):
    return [correo for correo in mail.outbox if correo.to == [direccion]]


class EnvioQueFallaPara(EmailBackend):
    """
    Guarda los correos en memoria, como en las pruebas, salvo los dirigidos a
    las direcciones de FALLAN, que fallan como un servidor que no responde.
    Cuenta las conexiones que se abren (una por cada envío que se prepara).
    """

    FALLAN = set()
    CONEXIONES = 0

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        type(self).CONEXIONES += 1

    def send_messages(self, messages):
        for mensaje in messages:
            if set(mensaje.to) & self.FALLAN:
                raise SMTPException("el servidor de correo no responde")
        return super().send_messages(messages)


class ServidorCaido(EmailBackend):
    """Un servidor de correo al que no se puede conectar: falla al abrir la conexión."""

    def open(self):
        raise ConnectionRefusedError("no se puede conectar al servidor de correo")

    def send_messages(self, messages):
        self.open()


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def direccion_del_sistema(settings):
    """La dirección del sistema, fija para las pruebas: con ella se arma el enlace."""
    settings.URL_DEL_SISTEMA = DIRECCION


@pytest.fixture
def envio(settings):
    """El correo de las pruebas, con las fallas que se le pidan."""
    EnvioQueFallaPara.FALLAN = set()
    EnvioQueFallaPara.CONEXIONES = 0
    settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFallaPara"
    return EnvioQueFallaPara


@pytest.fixture
def usuario_gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1), nombre_usuario="Gabriela", correo_usuario="gerente@gama.com"
    )


@pytest.fixture
def gerente(client, usuario_gerente):
    """Una sesión del gerente: tiene el permiso de realizar consultas."""
    client.force_login(usuario_gerente)
    return client


@pytest.fixture
def empleado(db):
    """Una sesión del empleado: ve los proveedores, pero no realiza consultas."""
    otro = Client()
    otro.force_login(crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="e@gama.com"))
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
    return Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")


@pytest.fixture
def lopez(db):
    return Proveedor.crear("López Herramientas", "contacto@lopez.com", "", "")


@pytest.fixture
def gomez(db):
    """Ferretera Gómez, dada de baja."""
    proveedor = Proveedor.crear("Ferretera Gómez", "pedidos@gomez.com", "", "")
    proveedor.dar_baja()
    return proveedor


@pytest.fixture
def datos_producto(db):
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


def producto(datos_producto, nombre, codigo, **cambios):
    return ProductoEmpaquetado.crear(
        **dict(datos_producto, nombre=nombre, cod_producto=codigo, **cambios)
    )


@pytest.fixture
def martillo(datos_producto):
    return producto(datos_producto, "Martillo carpintero", "MAR001")


@pytest.fixture
def clavos(datos_producto):
    """Caja de clavos 2 pulgadas (CLV001), fraccionable (CLV001F)."""
    return producto(
        datos_producto,
        "Caja de clavos 2 pulgadas",
        "CLV001",
        es_fraccionable=True,
        cod_fraccionable="CLV001F",
    )


@pytest.fixture
def goma(datos_producto):
    """Martillo de goma (MAR002), dado de baja."""
    dado_de_baja = producto(datos_producto, "Martillo de goma", "MAR002")
    dado_de_baja.dar_baja()
    return dado_de_baja


@pytest.fixture
def todo(perez, lopez, gomez, martillo, clavos, goma):
    return {"perez": perez, "lopez": lopez, "martillo": martillo, "clavos": clavos}


@pytest.fixture
def lista(todo):
    """Pérez y López, con 20 martillos y 5 cajas de clavos, en ese orden."""
    return datos([todo["perez"], todo["lopez"]], [(todo["martillo"], 20), (todo["clavos"], 5)])


@pytest.fixture
def registrada(gerente, lista, envio, django_capture_on_commit_callbacks):
    """La consulta de la lista, realizada el 15/11/2026 a las 10:30, con sus correos."""
    with freeze_time(AHORA), django_capture_on_commit_callbacks(execute=True):
        respuesta = aplicar(gerente, lista)
    assert respuesta.status_code == 200
    return Consulta.objects.get()


# ############################################################################
# 16. EL ACCESO — RF-20, D-888
# ############################################################################


class TestElAcceso:
    @pytest.mark.parametrize(
        "url", [URL_NUEVA, URL_PRODUCTOS, URL_BUSCAR, URL_AGREGAR, URL_CONFIRMAR, URL_VOLVER]
    )
    def test_sin_el_permiso_de_realizar_consultas(self, empleado, lista, url):
        """[CP-1590] pasos 1 a 6"""
        enviados = dict(lista, busqueda="martillo", cod_producto="MAR001")
        assert SIN_ACCESO in texto(pedido(empleado, url, enviados))

    def test_sin_el_permiso_no_se_registra(self, empleado, lista, envio, anuncios):
        """[CP-1590] paso 7"""
        respuesta = aplicar(empleado, lista)

        assert SIN_ACCESO in texto(respuesta)
        assert nada_registrado()
        assert mail.outbox == [] and anuncios == []

    @pytest.mark.parametrize(
        "url",
        [URL_NUEVA, URL_PRODUCTOS, URL_BUSCAR, URL_AGREGAR, URL_CONFIRMAR, URL_VOLVER, URL_APLICAR],
    )
    def test_sin_sesion(self, client, lista, url):
        """[CP-1590] paso 8"""
        if url in (URL_NUEVA, URL_BUSCAR):
            respuesta = client.get(reverse(url), lista)
        else:
            respuesta = client.post(reverse(url), lista)
        assert respuesta.url.startswith(reverse("usuarios:login"))
        assert nada_registrado()


# ############################################################################
# 17. LA VENTANA DE LOS PROVEEDORES — CU-32 pasos 1 a 4, CO-37 a CO-39, D-889
# ############################################################################


class TestLosProveedores:
    def test_la_ventana(self, gerente, todo):
        """[CP-1591]"""
        respuesta = pedido(gerente, URL_NUEVA)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "consulta de disponibilidad" in visto
        assert "seleccione los proveedores a consultar" in visto
        assert "proveedores" in visto and "seleccionados" in visto
        casillas = re.findall(r'<input type="checkbox" name="proveedores" value="(\d+)"', contenido)
        # Solo los activos, ordenados por nombre: Pérez y López (Gómez está dado de baja).
        assert casillas == [str(todo["perez"].pk), str(todo["lopez"].pk)]
        assert visto.index("distribuidora pérez s.r.l.") < visto.index("lópez herramientas")
        assert "ferretera gómez" not in visto
        assert f'hx-post="{reverse(URL_PRODUCTOS)}"' in contenido
        assert re.search(r"<button\b[^>]*>\s*aceptar\s*</button>", contenido)
        assert re.search(
            r'<button\b[^>]*onclick="cerrarmodal\(\)"[^>]*>\s*cancelar\s*</button>', contenido
        )
        assert nada_registrado()

    def test_sin_proveedores_activos(self, gerente, gomez):
        """[CP-1592]"""
        respuesta = pedido(gerente, URL_NUEVA)

        assert "no hay proveedores activos." in texto(respuesta)
        assert 'type="checkbox"' not in pagina(respuesta)

    def test_sin_elegir_ninguno(self, gerente, todo):
        """[CP-1593]"""
        respuesta = pedido(gerente, URL_PRODUCTOS, {"proveedores": []})

        assert "debe seleccionar al menos un proveedor." in texto(respuesta)
        assert "seleccione los proveedores a consultar" in texto(respuesta)
        assert nada_registrado()

    @pytest.mark.parametrize("otro", ["gomez", "inexistente", "texto"])
    def test_un_proveedor_que_no_sirve(self, gerente, todo, gomez, otro):
        """[CP-1594]"""
        valor = {"gomez": gomez.pk, "inexistente": 9999, "texto": "pérez"}[otro]
        respuesta = pedido(gerente, URL_PRODUCTOS, {"proveedores": [todo["perez"].pk, valor]})

        assert PROVEEDOR_INEXISTENTE in texto(respuesta)
        assert "seleccione los proveedores a consultar" in texto(respuesta)
        # Lo elegido que sí sirve sigue marcado.
        assert re.search(
            rf'<input type="checkbox" name="proveedores" value="{todo["perez"].pk}"[^>]*checked',
            pagina(respuesta),
        )

    def test_aceptar_abre_los_productos(self, gerente, todo):
        """[CP-1595]"""
        respuesta = pedido(
            gerente, URL_PRODUCTOS, {"proveedores": [todo["lopez"].pk, todo["perez"].pk]}
        )
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "seleccione los productos de la consulta y sus cantidades" in visto
        assert 'placeholder="buscar producto' in contenido
        assert f'hx-get="{reverse(URL_BUSCAR)}"' in contenido
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        assert [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)] == [
            "nombre",
            "código",
            "cant.",
            "",
        ]
        assert "todavía no se agregó ningún producto." in visto
        assert re.search(r'<textarea\b[^>]*name="mensaje"[^>]*maxlength="200"', contenido)
        # Los proveedores viajan ocultos, ordenados por nombre.
        assert ocultos(respuesta)["proveedores"] == [str(todo["perez"].pk), str(todo["lopez"].pk)]
        assert f'hx-post="{reverse(URL_CONFIRMAR)}"' in contenido
        assert re.search(
            r'<button\b[^>]*onclick="cerrarmodal\(\)"[^>]*>\s*cancelar\s*</button>', contenido
        )
        assert nada_registrado()


# ############################################################################
# 18. EL BUSCADOR Y LA LISTA DE PRODUCTOS — CU-32 paso 6, CO-40, D-890
# ############################################################################


class TestElBuscador:
    @pytest.mark.parametrize(
        "busqueda, esperados",
        [
            ("MARTILLO", ["martillo carpintero – mar001"]),
            ("clv", ["caja de clavos 2 pulgadas – clv001"]),
            ("  mar0  ", ["martillo carpintero – mar001"]),
        ],
        ids=["nombre", "codigo", "espacios"],
    )
    def test_por_nombre_o_codigo(self, gerente, todo, busqueda, esperados):
        """[CP-1596] pasos 1 a 3"""
        # Solo los empaquetados activos: no el fraccionado CLV001F ni el dado de baja MAR002.
        assert sugeridos(pedido(gerente, URL_BUSCAR, {"busqueda": busqueda})) == esperados

    def test_cada_sugerencia_agrega_su_producto(self, gerente, todo):
        """[CP-1596] paso 4"""
        contenido = pagina(pedido(gerente, URL_BUSCAR, {"busqueda": "martillo"}))

        boton = re.search(r'<button\b[^>]*class="sugerencia-item"[^>]*>', contenido).group(0)
        assert f'hx-post="{reverse(URL_AGREGAR)}"' in boton
        assert "mar001" in boton

    def test_hasta_diez_ordenadas_por_nombre(self, gerente, datos_producto):
        """[CP-1596] paso 5"""
        for numero in range(12, 0, -1):
            producto(datos_producto, f"Tornillo {numero:02d}", f"TOR{numero:03d}")

        assert sugeridos(pedido(gerente, URL_BUSCAR, {"busqueda": "tornillo"})) == [
            f"tornillo {n:02d} – tor{n:03d}" for n in range(1, 11)
        ]

    @pytest.mark.parametrize(
        "busqueda, mensaje",
        [
            ("   ", "escriba el nombre o el código del producto."),
            ("", "escriba el nombre o el código del producto."),
            ("zzz", "no se encontraron productos que coincidan con la búsqueda."),
        ],
    )
    def test_sin_texto_o_sin_coincidencias(self, gerente, todo, busqueda, mensaje):
        """[CP-1596] pasos 6 a 8"""
        respuesta = pedido(gerente, URL_BUSCAR, {"busqueda": busqueda})

        assert sugeridos(respuesta) == []
        assert mensaje in texto(respuesta)


class TestLaLista:
    def test_agregar_un_producto(self, gerente, todo):
        """[CP-1597] paso 1"""
        respuesta = pedido(
            gerente, URL_AGREGAR, dict(datos([todo["perez"]]), cod_producto="MAR001")
        )
        contenido = pagina(respuesta)

        assert filas(respuesta) == [("martillo carpintero", "mar001", "1")]
        campo = re.search(r'<input\b[^>]*name="cantidades"[^>]*>', contenido).group(0)
        assert 'type="number"' in campo
        assert 'min="1"' in campo and 'max="100000"' in campo and 'step="1"' in campo
        assert ocultos(respuesta)["productos"] == [str(todo["martillo"].pk)]
        assert re.search(
            r'<button\b[^>]*aria-label="quitar martillo carpintero de la lista"', contenido
        )
        assert nada_registrado()

    def test_agregar_otro_conserva_lo_escrito(self, gerente, todo):
        """[CP-1597] paso 2"""
        enviados = datos([todo["perez"]], [(todo["martillo"], "25")], cod_producto="CLV001")

        respuesta = pedido(gerente, URL_AGREGAR, enviados)

        assert filas(respuesta) == [
            ("martillo carpintero", "mar001", "25"),
            ("caja de clavos 2 pulgadas", "clv001", "1"),
        ]

    def test_un_producto_repetido(self, gerente, todo):
        """[CP-1598]"""
        enviados = datos([todo["perez"]], [(todo["martillo"], "25")], cod_producto="MAR001")

        respuesta = pedido(gerente, URL_AGREGAR, enviados)

        assert "el producto ya está en la lista." in texto(respuesta)
        assert filas(respuesta) == [("martillo carpintero", "mar001", "25")]

    @pytest.mark.parametrize("codigo", ["MAR002", "CLV001F", "NOEXISTE", ""])
    def test_un_producto_que_no_sirve(self, gerente, todo, codigo):
        """[CP-1599]"""
        enviados = datos([todo["perez"]], [(todo["martillo"], "25")], cod_producto=codigo)

        respuesta = pedido(gerente, URL_AGREGAR, enviados)

        assert PRODUCTO_INEXISTENTE in texto(respuesta)
        assert filas(respuesta) == [("martillo carpintero", "mar001", "25")]


# ############################################################################
# 19. LOS DATOS DE LA CONSULTA — CU-32 pasos 5 y 6, DSD de CO-40 y CO-41, D-891
# ############################################################################


class TestLosDatos:
    def test_sin_productos(self, gerente, todo):
        """[CP-1600]"""
        respuesta = pedido(gerente, URL_CONFIRMAR, datos([todo["perez"]]))

        assert "debe seleccionar al menos un producto." in texto(respuesta)
        assert "seleccione los productos de la consulta y sus cantidades" in texto(respuesta)
        assert nada_registrado()

    @pytest.mark.parametrize(
        "cantidad, mensaje",
        [
            ("", "la cantidad es obligatoria."),
            ("0", "la cantidad debe ser al menos 1."),
            ("-3", "la cantidad debe ser al menos 1."),
            ("2.5", "la cantidad debe ser un número entero."),
            ("diez", "la cantidad debe ser un número entero."),
            ("100001", "la cantidad no puede superar 100.000."),
        ],
    )
    def test_una_cantidad_invalida(self, gerente, todo, cantidad, mensaje):
        """[CP-1601] pasos 1 a 6"""
        enviados = datos([todo["perez"]], [(todo["martillo"], "20"), (todo["clavos"], cantidad)])

        respuesta = pedido(gerente, URL_CONFIRMAR, enviados)

        # El error va en la fila del producto, no en la del otro.
        assert mensaje in visible(fila_de(respuesta, "CLV001"))
        assert mensaje not in visible(fila_de(respuesta, "MAR001"))
        assert "¿está seguro" not in texto(respuesta)

    @pytest.mark.parametrize("cantidad", ["1", "100000"])
    def test_las_cantidades_limite(self, gerente, todo, cantidad):
        """[CP-1601] pasos 7 y 8"""
        enviados = datos([todo["perez"]], [(todo["martillo"], cantidad)])

        assert "¿está seguro" in texto(pedido(gerente, URL_CONFIRMAR, enviados))

    @pytest.mark.parametrize(
        "mensaje, error",
        [
            ("", "el mensaje es obligatorio."),
            ("    ", "el mensaje es obligatorio."),
            ("x" * 201, "el mensaje no puede superar los 200 caracteres."),
        ],
        ids=["vacio", "espacios", "largo"],
    )
    def test_el_mensaje(self, gerente, todo, mensaje, error):
        """[CP-1602] pasos 1 a 3"""
        enviados = datos([todo["perez"]], [(todo["martillo"], "20")], mensaje=mensaje)

        respuesta = pedido(gerente, URL_CONFIRMAR, enviados)

        assert error in texto(respuesta)
        assert "¿está seguro" not in texto(respuesta)

    def test_el_mensaje_limite(self, gerente, todo):
        """[CP-1602] paso 4"""
        enviados = datos(
            [todo["perez"]], [(todo["martillo"], "20")], mensaje="  " + "x" * 200 + "  "
        )

        respuesta = pedido(gerente, URL_CONFIRMAR, enviados)

        assert "¿está seguro" in texto(respuesta)
        assert ocultos(respuesta)["mensaje"] == ["x" * 200]

    def test_con_errores_se_conserva_todo(self, gerente, todo):
        """[CP-1603]"""
        enviados = datos(
            [todo["perez"], todo["lopez"]],
            [(todo["martillo"], "20"), (todo["clavos"], "0")],
            mensaje="Necesitamos reponer stock.",
        )

        respuesta = pedido(gerente, URL_CONFIRMAR, enviados)

        assert filas(respuesta) == [
            ("martillo carpintero", "mar001", "20"),
            ("caja de clavos 2 pulgadas", "clv001", "0"),
        ]
        assert re.search(
            r'<textarea\b[^>]*name="mensaje"[^>]*>\s*necesitamos reponer stock.\s*</textarea>',
            pagina(respuesta),
        )
        assert ocultos(respuesta)["proveedores"] == [str(todo["perez"].pk), str(todo["lopez"].pk)]
        assert nada_registrado()


# ############################################################################
# 20. LA CONFIRMACIÓN — D-892
# ############################################################################


class TestLaConfirmacion:
    def test_la_ventana(self, gerente, lista, todo, anuncios):
        """[CP-1604]"""
        respuesta = pedido(gerente, URL_CONFIRMAR, lista)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        assert "¿está seguro de que quiere realizar la consulta de disponibilidad?" in visto
        assert "distribuidora pérez s.r.l." in visto and "lópez herramientas" in visto
        assert visto.index("distribuidora pérez s.r.l.") < visto.index("lópez herramientas")
        assert "martillo carpintero – mar001: 20" in visto
        assert "caja de clavos 2 pulgadas – clv001: 5" in visto
        assert visto.index("mar001: 20") < visto.index("clv001: 5")
        assert "necesitamos reponer stock." in visto
        assert ocultos(respuesta) == {
            "proveedores": [str(todo["perez"].pk), str(todo["lopez"].pk)],
            "productos": [str(todo["martillo"].pk), str(todo["clavos"].pk)],
            "cantidades": ["20", "5"],
            "mensaje": ["Necesitamos reponer stock."],
        }
        assert f'hx-post="{reverse(URL_APLICAR)}"' in contenido
        assert f'hx-post="{reverse(URL_VOLVER)}"' in contenido
        assert nada_registrado()
        assert anuncios == [] and mail.outbox == []

    def test_cancelar_vuelve_con_todo(self, gerente, lista, todo):
        """[CP-1605]"""
        respuesta = pedido(gerente, URL_VOLVER, lista)

        assert "seleccione los productos de la consulta y sus cantidades" in texto(respuesta)
        assert filas(respuesta) == [
            ("martillo carpintero", "mar001", "20"),
            ("caja de clavos 2 pulgadas", "clv001", "5"),
        ]
        assert re.search(
            r'<textarea\b[^>]*name="mensaje"[^>]*>\s*necesitamos reponer stock.\s*</textarea>',
            pagina(respuesta),
        )
        assert ocultos(respuesta)["proveedores"] == [str(todo["perez"].pk), str(todo["lopez"].pk)]
        assert "¿está seguro" not in texto(respuesta)
        assert nada_registrado()


# ############################################################################
# 21. PROVEEDORES Y PRODUCTOS QUE DEJAN DE SERVIR — D-893
# ############################################################################


class TestLoQueDejaDeServir:
    @pytest.mark.parametrize("url", [URL_AGREGAR, URL_CONFIRMAR, URL_VOLVER, URL_APLICAR])
    def test_un_proveedor_dado_de_baja(self, gerente, lista, todo, envio, url):
        """[CP-1606] pasos 1 a 4"""
        todo["lopez"].dar_baja()

        respuesta = pedido(gerente, url, dict(lista, cod_producto="MAR002"))

        assert es_aviso(respuesta, PROVEEDOR_INEXISTENTE)
        if url == URL_AGREGAR:
            # La lista la reemplaza: el aviso va al contenedor de las ventanas.
            assert respuesta.headers.get("HX-Retarget") == "#modal-contenedor"
        assert nada_registrado()
        assert mail.outbox == []

    @pytest.mark.parametrize("url", [URL_CONFIRMAR, URL_VOLVER, URL_APLICAR])
    def test_un_proveedor_que_no_existe(self, gerente, lista, url):
        """[CP-1606] paso 5"""
        respuesta = pedido(gerente, url, dict(lista, proveedores=lista["proveedores"] + [9999]))

        assert es_aviso(respuesta, PROVEEDOR_INEXISTENTE)
        assert nada_registrado()

    @pytest.mark.parametrize("url", [URL_AGREGAR, URL_CONFIRMAR, URL_APLICAR])
    def test_un_producto_dado_de_baja(
        self, gerente, lista, todo, datos_producto, envio, url, anuncios
    ):
        """[CP-1607] pasos 1 a 3"""
        producto(datos_producto, "Pinza universal", "PIN001")
        todo["clavos"].dar_baja()

        respuesta = pedido(gerente, url, dict(lista, cod_producto="PIN001"))

        assert PRODUCTO_INEXISTENTE in texto(respuesta)
        # Al agregar, la pinza se agrega igual; la lista queda sin los clavos.
        esperadas = [("martillo carpintero", "mar001", "20")]
        if url == URL_AGREGAR:
            esperadas.append(("pinza universal", "pin001", "1"))
        assert filas(respuesta) == esperadas
        assert "¿está seguro" not in texto(respuesta)
        assert nada_registrado()
        assert mail.outbox == [] and anuncios == []

    @pytest.mark.parametrize("valor", ["9999", "texto"])
    def test_un_producto_que_no_existe(self, gerente, lista, valor):
        """[CP-1607] paso 4"""
        enviados = dict(lista, productos=lista["productos"] + [valor], cantidades=["20", "5", "3"])

        respuesta = pedido(gerente, URL_CONFIRMAR, enviados)

        assert PRODUCTO_INEXISTENTE in texto(respuesta)
        assert [codigo for _, codigo, _ in filas(respuesta)] == ["mar001", "clv001"]

    def test_un_fraccionado(self, gerente, lista, todo):
        """[CP-1607] paso 5"""
        fraccionado = Producto.objects.get(cod_producto="CLV001F")
        enviados = dict(lista, productos=[todo["martillo"].pk, fraccionado.pk])

        respuesta = pedido(gerente, URL_CONFIRMAR, enviados)

        assert PRODUCTO_INEXISTENTE in texto(respuesta)
        assert [codigo for _, codigo, _ in filas(respuesta)] == ["mar001"]


class TestUnProductoRepetido:
    """Lo enviado alterado: el mismo producto dos veces en la lista (D-900)."""

    @pytest.fixture
    def repetido(self, lista, todo):
        return dict(
            lista,
            productos=[todo["martillo"].pk, todo["martillo"].pk, todo["clavos"].pk],
            cantidades=["20", "7", "5"],
        )

    def test_la_confirmacion_lo_cuenta_una_vez(self, gerente, todo, repetido):
        """[CP-1622] paso 1"""
        respuesta = pedido(gerente, URL_CONFIRMAR, repetido)
        visto = texto(respuesta)

        assert visto.count("martillo carpintero – mar001") == 1
        assert "martillo carpintero – mar001: 20" in visto
        assert ocultos(respuesta)["productos"] == [str(todo["martillo"].pk), str(todo["clavos"].pk)]
        assert ocultos(respuesta)["cantidades"] == ["20", "5"]

    def test_se_registra_una_vez(
        self, gerente, todo, repetido, envio, django_capture_on_commit_callbacks
    ):
        """[CP-1622] paso 2"""
        with django_capture_on_commit_callbacks(execute=True):
            aplicar(gerente, repetido)

        consulta = Consulta.objects.get()
        for respuesta in consulta.respuestas.all():
            assert [(i.producto, i.cant_solicitada) for i in respuesta.items.order_by("pk")] == [
                (todo["martillo"], 20),
                (todo["clavos"], 5),
            ]


# ############################################################################
# 22. EL REGISTRO DE LA CONSULTA — CU-32 paso 7, CO-37 a CO-41, D-894
# ############################################################################


class TestElRegistro:
    def test_lo_que_queda_registrado(
        self, gerente, usuario_gerente, lista, todo, envio, django_capture_on_commit_callbacks
    ):
        """[CP-1608] paso 1"""
        enviados = dict(lista, mensaje="  Necesitamos reponer stock.  ")
        with freeze_time(AHORA), django_capture_on_commit_callbacks(execute=False):
            aplicar(gerente, enviados)

        consulta = Consulta.objects.get()
        assert (
            consulta.cod_consulta,
            consulta.usuario,
            consulta.es_automatica,
            consulta.fecha_hora_creacion,
            consulta.fecha_hora_expiracion,
            consulta.mensaje,
            consulta.estado,
        ) == (
            "CON-00000001",
            usuario_gerente,
            False,
            AHORA,
            en_hora(17, 10, 30),
            "Necesitamos reponer stock.",
            "Pendiente",
        )
        respuestas = consulta.respuestas.order_by("proveedor__nombre_proveedor")
        assert [
            (
                r.proveedor,
                r.estado,
                r.precio_total_consulta,
                r.fecha_hora_respuesta,
                r.enviado,
                len(r.codigo_enlace),
            )
            for r in respuestas
        ] == [
            (todo["perez"], "Pendiente", None, None, False, 64),
            (todo["lopez"], "Pendiente", None, None, False, 64),
        ]
        for respuesta in respuestas:
            assert [
                (i.producto, i.cant_solicitada, i.precio_unit, i.precio_total, i.hay_disponible)
                for i in respuesta.items.order_by("pk")
            ] == [
                (todo["martillo"], 20, None, None, None),
                (todo["clavos"], 5, None, None, None),
            ]
        # Los correos se mandan después, en segundo plano.
        assert mail.outbox == []

    def test_lleva_a_la_pantalla_de_consultas(
        self, gerente, lista, envio, django_capture_on_commit_callbacks
    ):
        """[CP-1608] paso 2"""
        # La pantalla se pide a la misma hora: con la hora real, la sesión
        # habría vencido por inactividad desde las 10:30.
        with freeze_time(AHORA):
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = aplicar(gerente, lista)
            pantalla = gerente.get(reverse(URL_CONSULTAS))

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_CONSULTAS)
        mensajes = texto(pantalla)
        assert EXITO.lower() in mensajes
        assert "con-00000001" in mensajes

    def test_el_anuncio(
        self, gerente, usuario_gerente, lista, envio, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1608] paso 3"""
        with freeze_time(AHORA), django_capture_on_commit_callbacks(execute=True):
            aplicar(gerente, lista)

        assert anuncios == [
            {
                "usuario": usuario_gerente,
                "operacion": "Consulta de disponibilidad",
                "detalle": "CON-00000001 a 2 proveedores, 2 productos",
                "exito": True,
                "error": None,
            }
        ]

    def test_en_singular(self, gerente, todo, envio, anuncios, django_capture_on_commit_callbacks):
        """[CP-1609]"""
        enviados = datos([todo["perez"]], [(todo["martillo"], 1)])
        with django_capture_on_commit_callbacks(execute=True):
            aplicar(gerente, enviados)

        assert [a["detalle"] for a in anuncios] == ["CON-00000001 a 1 proveedor, 1 producto"]

    def test_el_codigo_siguiente(
        self, gerente, lista, todo, envio, django_capture_on_commit_callbacks
    ):
        """[CP-1610]"""
        with django_capture_on_commit_callbacks(execute=True):
            aplicar(gerente, lista)
            aplicar(gerente, datos([todo["lopez"]], [(todo["clavos"], 2)]))

        assert list(Consulta.objects.order_by("pk").values_list("cod_consulta", flat=True)) == [
            "CON-00000001",
            "CON-00000002",
        ]

    def test_una_falla_inesperada(
        self, gerente, usuario_gerente, lista, envio, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1611]"""
        with patch.object(Consulta, "save", side_effect=DatabaseError("sin conexión")):
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = aplicar(gerente, lista)

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_CONSULTAS)
        assert "no se pudo realizar la consulta de disponibilidad." in texto(
            gerente.get(reverse(URL_CONSULTAS))
        )
        assert nada_registrado()
        assert mail.outbox == []
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (usuario_gerente, "Consulta de disponibilidad", False)
        ]


class TestLaVerificacionAlRegistrar:
    def test_consultar_vuelve_a_controlar(self, usuario_gerente, todo):
        """[CP-1612] pasos 1 y 2"""
        todo["lopez"].dar_baja()
        with pytest.raises(ValidationError) as rechazo:
            Consulta.consultar(
                usuario_gerente, [todo["perez"], todo["lopez"]], [(todo["martillo"], 20)], "Hola."
            )
        assert rechazo.value.messages == ["El proveedor no existe."]

        todo["martillo"].dar_baja()
        with pytest.raises(ValidationError) as rechazo:
            Consulta.consultar(usuario_gerente, [todo["perez"]], [(todo["martillo"], 20)], "Hola.")
        assert rechazo.value.messages == ["El producto no existe."]
        assert nada_registrado()


@pytest.mark.django_db(transaction=True)
class TestLaBajaSimultanea:
    def test_el_registro_espera_a_la_baja_del_producto(self, perez, martillo, usuario_gerente):
        """[CP-1612] paso 3"""
        with transaction.atomic():
            Producto.objects.select_for_update().get(pk=martillo.pk)
            ProductoEmpaquetado.objects.filter(pk=martillo.pk).update(baja=True)
            hilo, salida = en_otra_conexion(
                lambda: Consulta.consultar(
                    usuario_gerente,
                    [Proveedor.objects.get(pk=perez.pk)],
                    [(ProductoEmpaquetado.objects.get(pk=martillo.pk), 20)],
                    "Hola.",
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == ["El producto no existe."]
        assert Consulta.objects.count() == 0


# ############################################################################
# 23. LOS CORREOS A LOS PROVEEDORES — CU-32 paso 7, D-895
# ############################################################################


class TestLosCorreos:
    def test_un_correo_por_proveedor(self, registrada, todo):
        """[CP-1613] paso 1"""
        assert sorted(c.to[0] for c in mail.outbox) == ["contacto@lopez.com", "ventas@perez.com.ar"]
        [correo] = correos_a("ventas@perez.com.ar")
        codigo = ENLACE.search(correo.body).group(1)
        assert correo.subject == "Consulta de disponibilidad CON-00000001"
        assert correo.body == (
            "Hola Distribuidora Pérez S.R.L.:\n\n"
            "Necesitamos reponer stock.\n\n"
            "Productos consultados:\n"
            "- Martillo carpintero (MAR001): 20\n"
            "- Caja de clavos 2 pulgadas (CLV001): 5\n\n"
            "Podés responder la consulta desde este enlace, de uso único y válido hasta el "
            "17/11/2026 a las 10:30:\n"
            f"{DIRECCION}/proveedores/responder/{codigo}/\n\n"
            "-Gama"
        )

    def test_el_enlace_de_cada_respuesta(self, registrada, todo):
        """[CP-1613] paso 2"""
        codigos = {}
        for proveedor in (todo["perez"], todo["lopez"]):
            [correo] = correos_a(proveedor.correo_proveedor)
            codigos[proveedor.pk] = ENLACE.search(correo.body).group(1)
            respuesta = registrada.respuestas.get(proveedor=proveedor)
            assert respuesta.enviado is True
            assert respuesta.codigo_enlace == huella(codigos[proveedor.pk])
        assert codigos[todo["perez"].pk] != codigos[todo["lopez"].pk]
        assert all(len(codigo) >= 40 for codigo in codigos.values())

    def test_el_codigo_se_genera_al_enviar(
        self, gerente, lista, envio, django_capture_on_commit_callbacks
    ):
        """[CP-1613] paso 3"""
        with django_capture_on_commit_callbacks(execute=False) as pendientes:
            aplicar(gerente, lista)
        antes = dict(RespuestaProveedor.objects.values_list("pk", "codigo_enlace"))
        for pendiente in pendientes:
            pendiente()

        despues = dict(RespuestaProveedor.objects.values_list("pk", "codigo_enlace"))
        assert set(antes) == set(despues)
        for pk in antes:
            assert despues[pk] != antes[pk]
        codigos = [ENLACE.search(c.body).group(1) for c in mail.outbox]
        assert sorted(huella(c) for c in codigos) == sorted(despues.values())

    def test_una_sola_conexion(
        self, gerente, todo, datos_producto, envio, django_capture_on_commit_callbacks
    ):
        """[CP-1614]"""
        tercero = Proveedor.crear("Bulonera Norte", "bulonera@norte.com", "", "")
        enviados = datos([todo["perez"], todo["lopez"], tercero], [(todo["martillo"], 20)])
        with django_capture_on_commit_callbacks(execute=False) as pendientes:
            aplicar(gerente, enviados)
        envio.CONEXIONES = 0
        for pendiente in pendientes:
            pendiente()

        assert len(mail.outbox) == 3
        assert envio.CONEXIONES == 1

    def test_el_codigo_no_queda_a_la_vista(
        self, gerente, lista, envio, anuncios, caplog, django_capture_on_commit_callbacks
    ):
        """[CP-1615]"""
        caplog.set_level(logging.DEBUG)
        with django_capture_on_commit_callbacks(execute=True):
            respuesta = aplicar(gerente, lista)
        codigos = [ENLACE.search(c.body).group(1) for c in mail.outbox]
        pantalla = gerente.get(reverse(URL_CONSULTAS)).content.decode()

        for codigo in codigos:
            assert codigo not in respuesta.content.decode()
            assert codigo not in pantalla
            assert all(codigo not in str(a) for a in anuncios)
            assert codigo not in caplog.text


# ############################################################################
# 24. LOS CORREOS QUE FALLAN — CU-32 excepción 7, D-785, D-896
# ############################################################################


class TestLosCorreosQueFallan:
    def test_falla_uno(
        self, gerente, lista, todo, envio, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1616] [CP-2239] paso 1"""
        envio.FALLAN = {"contacto@lopez.com"}
        with django_capture_on_commit_callbacks(execute=True):
            aplicar(gerente, lista)
        consulta = Consulta.objects.get()

        assert consulta.estado == "Pendiente"
        assert consulta.respuestas.get(proveedor=todo["perez"]).enviado is True
        assert consulta.respuestas.get(proveedor=todo["lopez"]).enviado is False
        aviso = "No se pudo enviar el correo de la consulta CON-00000001 a: López Herramientas."
        # El aviso lleva a quien hizo la consulta: la gerente (D-1271).
        assert consulta.usuario.correo_usuario == "gerente@gama.com"
        assert anuncios[1:] == [
            {
                "usuario": consulta.usuario,
                "operacion": "Correos de consulta no enviados",
                "detalle": aviso,
                "exito": True,
                "error": None,
            }
        ]
        [al_gerente] = correos_a("gerente@gama.com")
        assert al_gerente.subject == "Correos no enviados: CON-00000001"
        assert al_gerente.body == f"{aviso}\n\n-Gama"

    def test_fallan_todos(
        self, gerente, lista, todo, envio, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1617]"""
        envio.FALLAN = {"contacto@lopez.com", "ventas@perez.com.ar"}
        with django_capture_on_commit_callbacks(execute=True):
            aplicar(gerente, lista)
        consulta = Consulta.objects.get()

        assert consulta.estado == "Errónea"
        assert list(consulta.respuestas.values_list("enviado", flat=True)) == [False, False]
        aviso = (
            "No se pudo enviar el correo a ningún proveedor: la consulta CON-00000001 pasó a "
            "errónea."
        )
        assert [(a["operacion"], a["detalle"]) for a in anuncios[1:]] == [
            ("Correos de consulta no enviados", aviso)
        ]
        [al_gerente] = correos_a("gerente@gama.com")
        assert al_gerente.body == f"{aviso}\n\n-Gama"

    def test_el_servidor_de_correo_no_responde(
        self, gerente, lista, settings, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1618]"""
        settings.EMAIL_BACKEND = f"{__name__}.ServidorCaido"
        with django_capture_on_commit_callbacks(execute=True):
            respuesta = aplicar(gerente, lista)

        # El usuario ya vio que la consulta se realizó; el envío termina igual.
        assert respuesta.headers.get("HX-Redirect") == reverse(URL_CONSULTAS)
        assert Consulta.objects.get().estado == "Errónea"
        assert [a["operacion"] for a in anuncios] == [
            "Consulta de disponibilidad",
            "Correos de consulta no enviados",
        ]

    def test_sin_gerente_activo(
        self, gerente, usuario_gerente, lista, envio, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1619]"""
        envio.FALLAN = {"contacto@lopez.com"}
        with django_capture_on_commit_callbacks(execute=False) as pendientes:
            aplicar(gerente, lista)
        type(usuario_gerente).objects.filter(pk=usuario_gerente.pk).update(
            baja=True, estado="Inactivo"
        )
        for pendiente in pendientes:
            pendiente()

        assert correos_a("gerente@gama.com") == []
        assert [a["operacion"] for a in anuncios] == [
            "Consulta de disponibilidad",
            "Correos de consulta no enviados",
        ]


# ############################################################################
# 25. LA CONSULTA PENDIENTE Y LA BAJA DE UN PRODUCTO — DEP-02, D-898
# ############################################################################


class TestProductoEnConsultaPendiente:
    def test_segun_el_estado_de_la_consulta(self, registrada, todo, datos_producto):
        """[CP-1620] pasos 1 a 4"""
        pinza = producto(datos_producto, "Pinza universal", "PIN001")

        assert producto_en_consulta_pendiente(todo["martillo"]) is True
        assert producto_en_consulta_pendiente(todo["clavos"]) is True
        assert producto_en_consulta_pendiente(pinza) is False

        for estado in ("Finalizada", "Errónea"):
            Consulta.objects.update(estado=estado)
            assert producto_en_consulta_pendiente(todo["martillo"]) is False, estado

    def test_la_baja_del_producto(self, registrada, todo):
        """[CP-1620] paso 5"""
        with pytest.raises(ValidationError) as rechazo:
            todo["martillo"].dar_baja()

        assert rechazo.value.messages == [
            "No se puede dar de baja: el producto está en una consulta de disponibilidad "
            "pendiente."
        ]
        assert ProductoEmpaquetado.objects.get(pk=todo["martillo"].pk).baja is False


# ############################################################################
# 55. EL RECORRIDO COMPLETO DE CU-32 — D-1298
# ############################################################################


class TestElRecorridoCompletoDeLaConsulta:
    def test_recorrido_completo_de_una_consulta_de_disponibilidad(
        self, gerente, usuario_gerente, todo, envio, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-2266]"""
        perez, lopez = todo["perez"], todo["lopez"]
        martillo, clavos = todo["martillo"], todo["clavos"]
        with freeze_time(AHORA):
            # 1. El botón de la pantalla abre la ventana con los proveedores activos.
            assert reverse(URL_NUEVA) in pagina(gerente.get(reverse("proveedores:proveedores")))
            ventana = texto(pedido(gerente, URL_NUEVA))
            assert "distribuidora pérez s.r.l." in ventana and "lópez herramientas" in ventana
            assert "ferretera gómez" not in ventana

            # 2. Elegir a Pérez y a López y aceptar: la ventana de los productos.
            productos = pedido(gerente, URL_PRODUCTOS, datos([perez, lopez]))
            assert "seleccione los productos de la consulta y sus cantidades" in texto(productos)

            # 3. Buscar y agregar los dos productos, con sus cantidades y el mensaje.
            assert sugeridos(pedido(gerente, URL_BUSCAR, {"busqueda": "martillo"})) == [
                "martillo carpintero – mar001"
            ]
            pedido(gerente, URL_AGREGAR, dict(datos([perez, lopez]), cod_producto="MAR001"))
            con_los_dos = pedido(
                gerente,
                URL_AGREGAR,
                dict(datos([perez, lopez], [(martillo, "20")]), cod_producto="CLV001"),
            )
            assert filas(con_los_dos) == [
                ("martillo carpintero", "mar001", "20"),
                ("caja de clavos 2 pulgadas", "clv001", "1"),
            ]

            # 4. "Aceptar": la confirmación, sin registrar nada.
            enviados = datos([perez, lopez], [(martillo, "20"), (clavos, "5")])
            confirmacion = pedido(gerente, URL_CONFIRMAR, enviados)
            assert "¿está seguro de que quiere realizar la consulta de disponibilidad?" in texto(
                confirmacion
            )
            assert nada_registrado()

            # 5. "Confirmar": la consulta queda pendiente, salen los correos y se anuncia.
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = aplicar(gerente, ocultos(confirmacion))
            pantalla = gerente.get(reverse(URL_CONSULTAS))

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_CONSULTAS)
        assert EXITO.lower() in texto(pantalla)
        consulta = Consulta.objects.get()
        assert (
            consulta.cod_consulta,
            consulta.usuario,
            consulta.estado,
            consulta.fecha_hora_expiracion,
            consulta.mensaje,
        ) == (
            "CON-00000001",
            usuario_gerente,
            "Pendiente",
            en_hora(17, 10, 30),
            "Necesitamos reponer stock.",
        )
        for proveedor in (perez, lopez):
            respuesta_del_proveedor = consulta.respuestas.get(proveedor=proveedor)
            assert (respuesta_del_proveedor.estado, respuesta_del_proveedor.enviado) == (
                "Pendiente",
                True,
            )
            assert [
                (i.producto, i.cant_solicitada)
                for i in respuesta_del_proveedor.items.order_by("pk")
            ] == [(martillo, 20), (clavos, 5)]
            [correo] = correos_a(proveedor.correo_proveedor)
            codigo = ENLACE.search(correo.body).group(1)
            assert respuesta_del_proveedor.codigo_enlace == huella(codigo)
            assert "válido hasta el 17/11/2026 a las 10:30" in correo.body
        assert [(a["usuario"], a["operacion"], a["exito"]) for a in anuncios] == [
            (usuario_gerente, "Consulta de disponibilidad", True)
        ]
