"""
Pruebas de la pantalla de clientes: la lista y la búsqueda por nombre o
apellido y por DNI (CU-114, CU-115) — Gestión Gama.

Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de
Django, como lo haría el navegador, y verifica lo que recibe el usuario (la
página) y la lista de clientes que la pantalla muestra.

Fuentes: CU-114, CU-115, RF-20, RF-21, la imagen de la pantalla aportada por el
autor y las decisiones del autor D-434 a D-440.

Del código existente no se toma nada: los nombres de la URL (clientes:clientes),
de los parámetros (q, campo, page) y de los datos que la pantalla entrega a la
plantilla (clientes, total_resultados) son los de D-440.

Los permisos no se simulan: se usan usuarios con distintos roles. El empleado
tiene el permiso de ver los clientes; "cajero" representa un rol sin ese
permiso. Los clientes se crean con las operaciones del modelo.
"""

import html
import re

import pytest
from django.test import Client
from django.urls import reverse

from apps.clientes.models import Cliente
from apps.comun.operaciones import operacion_realizada
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL = "clientes:clientes"


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, **parametros):
    """La pantalla completa, como al entrar desde el menú."""
    return cliente.get(reverse(URL), parametros)


def buscar(cliente, **parametros):
    """Solo la tabla, como al buscar desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(URL), parametros, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def nombres(respuesta):
    """Nombre y apellido de los clientes que muestra la pantalla (la página actual), en orden."""
    return [
        f"{cliente.nombre_cliente} {cliente.apellido_cliente}"
        for cliente in respuesta.context["clientes"]
    ]


def registrar(nombre, apellido, dni, correo, telefono):
    return Cliente.crear(nombre, apellido, dni, correo, telefono)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo. Sin contraseña: la sesión se inicia directamente."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente de pruebas con una sesión iniciada por un empleado."""
    client.force_login(usuario)
    return client


@pytest.fixture
def cliente_sin_permiso(db):
    """Cliente de pruebas con una sesión iniciada por un rol sin el permiso de ver los clientes."""
    otro = Client()
    otro.force_login(
        crear_usuario(
            roles=[rol_sin_permiso("clientes.ver_clientes")], correo_usuario="cajero@gama.com"
        )
    )
    return otro


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def clientes(db):
    """
    Clientes de prueba:
      Benítez, Carlos   28456789  carlos.benitez@correo.com   3758421100       activo
      Benítez, Ana      1234567   ana.benitez@correo.com      543758421100123  activo
      Fernández, Laura  33210987  laura.fernandez@correo.com  3758465522       activo
      Romero, Diego     40112334  diego.romero@correo.com     3758498877       dado de baja
    """
    registrar("Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100")
    registrar("Ana", "Benítez", "1234567", "ana.benitez@correo.com", "543758421100123")
    registrar("Laura", "Fernández", "33210987", "laura.fernandez@correo.com", "3758465522")
    registrar("Diego", "Romero", "40112334", "diego.romero@correo.com", "3758498877").dar_baja()


TODOS = ["Ana Benítez", "Carlos Benítez", "Laura Fernández", "Diego Romero"]


# ############################################################################
# 1. ACCESO A LA PANTALLA DE CLIENTES — CU-114 y CU-115 (precondición), D-437
# ############################################################################


class TestAccesoClientes:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db):
        """[CP-850]"""
        respuesta = client.get(reverse(URL))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_los_clientes(self, cliente_sin_permiso, clientes):
        """[CP-851]"""
        contenido = pagina(pedir(cliente_sin_permiso))

        assert "no tiene acceso" in contenido
        assert "benítez" not in contenido and "fernández" not in contenido

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_del_menu_segun_el_permiso(self, cliente, cliente_sin_permiso, con_permiso):
        """[CP-852]"""
        cliente_usado = cliente if con_permiso else cliente_sin_permiso

        contenido = pagina(pedir(cliente_usado))

        assert ('data-etiqueta="clientes"' in contenido) is con_permiso
        if con_permiso:
            boton = re.search(r'<a [^>]*data-etiqueta="clientes"[^>]*>', contenido).group(0)
            assert f'href="{reverse(URL)}"' in boton


# ############################################################################
# 2. LISTA DE CLIENTES — D-434, D-436
# ############################################################################


class TestListaClientes:
    def test_muestra_todos_ordenados_por_apellido_y_nombre(self, cliente, clientes):
        """[CP-853]"""
        assert nombres(pedir(cliente)) == TODOS

    def test_datos_de_cada_cliente(self, cliente, clientes):
        """[CP-854]"""
        contenido = texto(pedir(cliente))

        assert "carlos benítez 28.456.789 carlos.benitez@correo.com 3758421100 activo" in contenido
        assert "ana benítez 1.234.567 ana.benitez@correo.com 543758421100123 activo" in contenido
        assert "diego romero 40.112.334 diego.romero@correo.com 3758498877 inactivo" in contenido

    def test_paginacion_y_total(self, cliente, db):
        """[CP-855]"""
        letras = "ABCDEFGHIJKLMNOP"
        for numero, letra in enumerate(letras):
            registrar(
                "Juan", f"Cliente {letra}", f"{30000001 + numero}", "juan@correo.com", "3758000000"
            )

        primera, segunda = pedir(cliente), pedir(cliente, page=2)

        assert len(nombres(primera)) == 15
        assert len(nombres(segunda)) == 1
        assert set(nombres(primera)) | set(nombres(segunda)) == {
            f"Juan Cliente {letra}" for letra in letras
        }
        assert primera.context["total_resultados"] == 16
        assert "16 clientes" in texto(primera)

    @pytest.mark.parametrize("pedido", [buscar, pedir], ids=["al_buscar", "pantalla_completa"])
    def test_total_en_singular(self, cliente, clientes, pedido):
        """[CP-856]"""
        contenido = texto(pedido(cliente, q="laura", campo="nombre"))

        assert "1 cliente" in contenido
        assert "1 clientes" not in contenido

    def test_sin_resultados(self, cliente, clientes):
        """[CP-857]"""
        respuesta = buscar(cliente, q="xyz", campo="nombre")

        assert nombres(respuesta) == []
        assert respuesta.context["total_resultados"] == 0
        assert "no se encontraron clientes." in texto(respuesta)


# ############################################################################
# 3. BÚSQUEDA POR NOMBRE O APELLIDO Y POR DNI — CU-114, CU-115, D-435, D-439
# ############################################################################


class TestBusquedaClientes:
    @pytest.mark.parametrize(
        "busqueda, esperados",
        [
            ("carlos", ["Carlos Benítez"]),
            ("BENÍTEZ", ["Ana Benítez", "Carlos Benítez"]),  # sin distinguir mayúsculas
            ("nánd", ["Laura Fernández"]),  # contiene el texto
            ("Carlos Ben", ["Carlos Benítez"]),  # el nombre completo
            ("rome", ["Diego Romero"]),  # también los dados de baja
            ("Benitez", []),  # las tildes se distinguen
            ("  laura  ", ["Laura Fernández"]),
            ("", TODOS),  # sin texto no restringe
        ],
    )
    def test_buscar_por_nombre(self, cliente, clientes, busqueda, esperados):
        """[CP-858]"""
        assert nombres(buscar(cliente, q=busqueda, campo="nombre")) == esperados

    @pytest.mark.parametrize(
        "busqueda, esperados",
        [
            ("28456", ["Carlos Benítez"]),
            ("28.456", ["Carlos Benítez"]),  # sin contar los puntos escritos
            ("4", ["Ana Benítez", "Carlos Benítez", "Diego Romero"]),
            ("Carlos", []),
            ("", TODOS),
        ],
    )
    def test_buscar_por_dni(self, cliente, clientes, busqueda, esperados):
        """[CP-859]"""
        assert nombres(buscar(cliente, q=busqueda, campo="dni")) == esperados

    def test_busqueda_sin_boton(self, cliente, clientes):
        """[CP-860]"""
        contenido = pagina(pedir(cliente))
        respuesta = buscar(cliente, q="carlos", campo="nombre")

        assert 'name="q"' in contenido  # la barra de búsqueda
        selector = re.search(r'<select [^>]*name="campo".*?</select>', contenido, re.S).group(0)
        assert re.search(r'<option [^>]*value="nombre"[^>]*>\s*nombre\s*</option>', selector)
        assert re.search(r'<option [^>]*value="dni"[^>]*>\s*dni\s*</option>', selector)
        assert not re.search(r"<button[^>]*>\s*buscar\s*</button>", contenido)
        assert 'data-etiqueta="clientes"' not in pagina(respuesta)  # solo la tabla
        # el contador del encabezado, marcado para reemplazar al de la pantalla
        contador = re.search(
            r'<span [^>]*id="contador-clientes"[^>]*>(.*?)</span>', pagina(respuesta), re.S
        )
        assert contador, "la respuesta no trae el contador del encabezado"
        assert 'hx-swap-oob="true"' in contador.group(0)
        assert contador.group(1).split() == ["1", "cliente"]
        assert nombres(respuesta) == ["Carlos Benítez"]

    def test_las_consultas_no_se_anuncian(self, cliente, clientes, anuncios):
        """[CP-861]"""
        pedir(cliente)
        buscar(cliente, q="28", campo="dni")

        assert anuncios == []


# ############################################################################
# 4. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-435, D-436, D-439
# ############################################################################


class TestBusquedaAlterada:
    @pytest.mark.parametrize(
        "parametros, esperados",
        [
            ({"q": "rome", "campo": "otro"}, ["Diego Romero"]),  # busca por nombre
            ({"q": "car\x00los", "campo": "nombre"}, TODOS),  # la búsqueda no restringe
            ({"q": "carlos", "campo": "nom\x00bre"}, ["Carlos Benítez"]),  # busca por nombre
        ],
    )
    def test_un_dato_desconocido_o_que_no_se_puede_validar(
        self, cliente, clientes, parametros, esperados
    ):
        """[CP-862] pasos 1 a 3"""
        respuesta = buscar(cliente, **parametros)

        assert respuesta.status_code == 200
        assert nombres(respuesta) == esperados

    def test_los_enlaces_de_las_paginas_llevan_lo_validado(self, cliente, db):
        """[CP-862] paso 4"""
        for numero in range(16):
            registrar("Juan", "Gómez", f"{30000001 + numero}", "juan@correo.com", "3758000000")

        respuesta = buscar(cliente, q="gómez", campo="otro")

        assert len(nombres(respuesta)) == 15
        enlaces = [
            html.unescape(enlace)
            for enlace in re.findall(r'href="([^"]*page=2[^"]*)"', pagina(respuesta))
        ]
        assert enlaces
        for enlace in enlaces:
            assert "campo=nombre" in enlace
            assert "q=g%c3%b3mez" in enlace
            assert "otro" not in enlace
