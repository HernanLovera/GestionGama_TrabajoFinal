"""
Pruebas de la pantalla de pedidos: la lista, la búsqueda por código y los
filtros por estado y por fecha (CU-106 a CU-108, RF-24, imagen del autor) —
Gestión Gama.

Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de
Django, como el navegador, y verifica la página que recibe el usuario y la
lista que muestra, como la pestaña de las consultas de proveedores.

Fuentes: CU-106 a CU-108, RF-20, RF-24 y las decisiones del autor D-1001 a
D-1005. Los pedidos se guardan directamente en la base: su creación es del
paso 3. Los permisos no se simulan: el empleado tiene los tres permisos del
módulo; el "Consultor de pedidos", solo el de ver; el "Cajero", ninguno.
"""

import html
import re
from datetime import timedelta
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.pedidos.models import Pedido
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.usuarios.tests.conftest import rol_nuevo

from .conftest import en_hora, guardar_pedido

URL = "pedidos:pedidos"
URL_INVENTARIO = "inventario:inventario"


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, **parametros):
    """La pantalla completa, como al entrar desde el menú."""
    return cliente.get(reverse(URL), parametros)


def buscar(cliente, **parametros):
    """Solo la tabla, como al buscar o filtrar desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(URL), parametros, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def texto(respuesta):
    return visible(pagina(respuesta))


def menu(contenido):
    encontrado = re.search(r"<aside\b.*?</aside>", contenido, re.S)
    return encontrado.group(0) if encontrado else ""


def sin_menu(contenido):
    return re.sub(r"<aside\b.*?</aside>", "", contenido, flags=re.S)


def codigos(respuesta):
    """Los códigos de los pedidos que muestra la pantalla (la página actual), en orden."""
    return [pedido.cod_pedido for pedido in respuesta.context["pedidos"]]


def fila(respuesta, codigo):
    """La fila de la tabla del pedido con ese código."""
    filas = re.findall(r"<tr\b.*?</tr>", pagina(respuesta), re.S)
    return next(f for f in filas if codigo.lower() in f)


def boton(fragmento, rotulo):
    """El botón con ese rótulo, o None."""
    encontrado = re.search(
        rf"<button\b[^>]*>(?:(?!</button>).)*{re.escape(rotulo)}\s*</button>", fragmento, re.S
    )
    return encontrado.group(0) if encontrado else None


TODOS = ["PED-00000004", "PED-00000003", "PED-00000002", "PED-00000001"]


# ---------------------------------------------------------------------------- fixtures


def sesion(usuario):
    navegador = Client()
    navegador.force_login(usuario)
    return navegador


@pytest.fixture
def empleado(db):
    """El empleado: tiene los tres permisos de pedidos (D-1004)."""
    return sesion(crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com"))


@pytest.fixture
def consultor(db):
    """Un rol con solo el permiso de ver pedidos."""
    rol = rol_nuevo("Consultor de pedidos", "pedidos.ver_pedidos")
    return sesion(crear_usuario(roles=[rol], correo_usuario="consultor@gama.com"))


@pytest.fixture
def cajero(db):
    """Un rol con los permisos del empleado, menos el de ver pedidos."""
    rol = rol_sin_permiso("pedidos.ver_pedidos")
    return sesion(crear_usuario(roles=[rol], correo_usuario="cajero@gama.com"))


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def cuatro(productos, perez, lopez, gerente):
    """
    Los pedidos de la imagen del autor, con 20 MAR001 cada uno:
    PED-00000001 a Pérez, del 05/11 a las 09:00, Rechazado el 06/11 a las 10:00;
    PED-00000002 a López, del 10/11 a las 11:00, Recibido el 13/11 a las 16:00;
    PED-00000003 a López, del 16/11 a las 09:30, Pendiente;
    PED-00000004 a Pérez, del 18/11 a las 08:00, Pendiente.
    """
    martillo = [(productos["martillo"], 20, Decimal("190000.00"))]
    guardar_pedido(
        perez,
        gerente,
        martillo,
        numero=1,
        fecha_hora_creacion=en_hora(5, 9),
        estado_pedido="Rechazado",
        fecha_hora_finalizacion=en_hora(6, 10),
        razon_rechazo="Otro",
    )
    guardar_pedido(
        lopez,
        gerente,
        martillo,
        numero=2,
        fecha_hora_creacion=en_hora(10, 11),
        estado_pedido="Recibido",
        fecha_hora_finalizacion=en_hora(13, 16),
    )
    guardar_pedido(lopez, gerente, martillo, numero=3, fecha_hora_creacion=en_hora(16, 9, 30))
    guardar_pedido(perez, gerente, martillo, numero=4, fecha_hora_creacion=en_hora(18, 8))


@pytest.fixture
def dieciseis(productos, perez, gerente):
    """16 pedidos pendientes, PED-00000001 a PED-00000016, una hora después del anterior."""
    for numero in range(1, 17):
        guardar_pedido(
            perez,
            gerente,
            [(productos["martillo"], 20, Decimal("190000.00"))],
            numero=numero,
            fecha_hora_creacion=en_hora(1, 8) + timedelta(hours=numero),
        )


# ############################################################################
# 1. EL ACCESO Y EL BOTÓN DEL MENÚ — D-1001, D-1005
# ############################################################################


class TestElAcceso:
    def test_sin_sesion_o_sin_el_permiso(self, client, cajero, cuatro):
        """[CP-1855]"""
        assert client.get(reverse(URL)).url.startswith(reverse("usuarios:login"))

        contenido = pagina(pedir(cajero))
        assert "no tiene acceso" in contenido
        assert "ped-00000001" not in contenido

    def test_el_boton_del_menu(self, empleado, cajero, cuatro):
        """[CP-1856]"""
        contenido = menu(pagina(pedir(empleado)))
        boton_menu = re.search(r'<a [^>]*data-etiqueta="pedidos"[^>]*>', contenido)
        assert boton_menu, "falta el botón Pedidos"
        assert f'href="{reverse(URL)}"' in boton_menu.group(0)
        assert re.search(r'class="[^"]*\bactivo\b', boton_menu.group(0))

        otro = menu(pagina(cajero.get(reverse(URL_INVENTARIO))))
        assert 'data-etiqueta="pedidos"' not in otro


# ############################################################################
# 2. LA PANTALLA — D-1001, D-1002
# ############################################################################


class TestLaPantalla:
    def test_el_encabezado_la_barra_y_las_columnas(self, empleado, cuatro):
        """[CP-1857]"""
        respuesta = pedir(empleado)
        contenido = sin_menu(pagina(respuesta))
        visto = visible(contenido)

        assert "pedidos" in visto and "4 pedidos" in visto
        assert 'placeholder="buscar pedido"' in contenido
        assert re.search(r"<label\b[^>]*>\s*buscar\s*</label>", contenido)
        fecha = re.search(r'<input\b[^>]*name="fecha"[^>]*>', contenido)
        assert fecha and 'type="date"' in fecha.group(0)
        assert re.search(r"<label\b[^>]*>\s*fecha creación/finalización\s*</label>", contenido)
        assert boton(contenido, "limpiar filtros")
        assert boton(contenido, "crear pedido")

        opciones = re.findall(
            r'<input\b[^>]*type="radio"[^>]*name="estado"[^>]*value="([^"]*)"[^>]*>.*?'
            r'<span class="texto">\s*(.*?)\s*</span>',
            contenido,
            re.S,
        )
        assert opciones == [
            ("", "todos"),
            ("pendiente", "pendientes"),
            ("recibido", "recibidos"),
            ("rechazado", "rechazados"),
        ]
        todos = re.search(r'<input\b[^>]*name="estado"[^>]*value=""[^>]*>', contenido).group(0)
        assert "checked" in todos

        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        columnas = [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)]
        assert columnas == [
            "código",
            "fecha de creación",
            "fecha de finalización",
            "proveedor",
            "estado",
            "contenido pedido",
            "acciones",
        ]

    def test_la_lista(self, empleado, cuatro):
        """[CP-1858]"""
        respuesta = pedir(empleado)

        assert codigos(respuesta) == TODOS
        assert visible(fila(respuesta, "PED-00000004")) == (
            "ped-00000004 18/11/2026 — distribuidora pérez s.r.l. pendiente ver "
            "confirmar llegada rechazar pedido"
        )
        assert visible(fila(respuesta, "PED-00000002")) == (
            "ped-00000002 10/11/2026 13/11/2026 lópez herramientas recibido ver —"
        )
        assert visible(fila(respuesta, "PED-00000001")) == (
            "ped-00000001 05/11/2026 06/11/2026 distribuidora pérez s.r.l. rechazado ver —"
        )

    def test_los_botones_segun_los_permisos(self, empleado, consultor, cuatro):
        """[CP-1859]"""
        del_empleado = pedir(empleado)
        assert boton(sin_menu(pagina(del_empleado)), "crear pedido")
        for codigo in ("PED-00000004", "PED-00000003"):
            assert boton(fila(del_empleado, codigo), "confirmar llegada"), codigo
            assert boton(fila(del_empleado, codigo), "rechazar pedido"), codigo

        del_consultor = pedir(consultor)
        contenido = sin_menu(pagina(del_consultor))
        assert not boton(contenido, "crear pedido")
        assert not boton(contenido, "confirmar llegada")
        assert not boton(contenido, "rechazar pedido")
        for codigo in TODOS:
            assert boton(fila(del_consultor, codigo), "ver"), codigo

    def test_la_paginacion_y_el_total(self, empleado, dieciseis):
        """[CP-1860]"""
        primera = pedir(empleado)
        segunda = pedir(empleado, page=2)

        assert codigos(primera) == [f"PED-{n:08d}" for n in range(16, 1, -1)]
        assert codigos(segunda) == ["PED-00000001"]
        assert primera.context["total_resultados"] == 16
        assert "16 pedidos" in texto(primera)

        una = texto(buscar(empleado, q="00000016"))
        assert "1 pedido" in una and "1 pedidos" not in una

    def test_sin_pedidos_y_sin_resultados(self, empleado, db):
        """[CP-1861] paso 1"""
        assert "no hay pedidos registrados." in texto(pedir(empleado))

    def test_sin_resultados(self, empleado, cuatro):
        """[CP-1861] paso 2"""
        respuesta = buscar(empleado, q="999")

        assert codigos(respuesta) == []
        assert "no se encontraron pedidos que coincidan con la búsqueda." in texto(respuesta)
        assert "no hay pedidos registrados." not in texto(respuesta)
        assert "0 pedidos" in texto(respuesta)


# ############################################################################
# 3. LA BÚSQUEDA Y LOS FILTROS — D-1003
# ############################################################################


class TestLaBusquedaYLosFiltros:
    @pytest.mark.parametrize(
        "q, esperados",
        [
            ("00000002", ["PED-00000002"]),
            ("ped-00000002", ["PED-00000002"]),
            ("  PED-0000000  ", TODOS),
            ("", TODOS),
            ("Pérez", []),
        ],
        ids=["parte", "minusculas", "espacios", "sin-texto", "otro-dato"],
    )
    def test_buscar_por_codigo(self, empleado, cuatro, q, esperados):
        """[CP-1862]"""
        assert codigos(buscar(empleado, q=q)) == esperados

    @pytest.mark.parametrize(
        "estado, esperados",
        [
            ("Pendiente", ["PED-00000004", "PED-00000003"]),
            ("Recibido", ["PED-00000002"]),
            ("Rechazado", ["PED-00000001"]),
            ("", TODOS),
        ],
        ids=["pendientes", "recibidos", "rechazados", "todos"],
    )
    def test_filtrar_por_estado(self, empleado, cuatro, estado, esperados):
        """[CP-1863]"""
        assert codigos(buscar(empleado, estado=estado)) == esperados

    @pytest.mark.parametrize(
        "fecha, esperados",
        [
            ("2026-11-13", ["PED-00000002"]),
            ("2026-11-16", ["PED-00000003"]),
            ("2026-11-06", ["PED-00000001"]),
            ("2026-11-05", ["PED-00000001"]),
            ("2026-11-20", []),
        ],
        ids=["finalizado", "creado", "finalizado-otro", "creado-otro", "ninguno"],
    )
    def test_filtrar_por_fecha(self, empleado, cuatro, fecha, esperados):
        """[CP-1864]"""
        assert codigos(buscar(empleado, fecha=fecha)) == esperados

    def test_combinar_y_solo_la_tabla(self, empleado, cuatro):
        """[CP-1865] pasos 1 a 3"""
        assert codigos(buscar(empleado, estado="Pendiente", fecha="2026-11-16")) == ["PED-00000003"]
        assert codigos(buscar(empleado, q="00000003", estado="Recibido")) == []

        contenido = pagina(buscar(empleado, q="00000002"))
        assert "<aside" not in contenido
        assert "ped-00000002" in contenido
        contador = re.search(r'<span [^>]*id="contador-pedidos"[^>]*>(.*?)</span>', contenido, re.S)
        assert contador, "la respuesta no trae el contador del encabezado"
        assert 'hx-swap-oob="true"' in contador.group(0)
        assert contador.group(1).split() == ["1", "pedido"]

    def test_las_paginas_llevan_los_filtros(self, empleado, dieciseis):
        """[CP-1865] paso 4"""
        contenido = pagina(pedir(empleado, q="  ped  ", estado="Pendiente"))

        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', contenido)
        assert enlaces
        for enlace in enlaces:
            parametros = html.unescape(enlace)
            assert "q=ped" in parametros and "estado=pendiente" in parametros

    @pytest.mark.parametrize(
        "parametros",
        [
            {"q": "ped-0000\x000003"},
            {"estado": "Cancelado"},
            {"fecha": "31/02/2026"},
            {"fecha": "hoy"},
        ],
        ids=["busqueda-nula", "estado-desconocido", "fecha-imposible", "fecha-texto"],
    )
    def test_valores_que_no_se_pueden_validar(self, empleado, cuatro, parametros):
        """[CP-1866]"""
        assert codigos(pedir(empleado, **parametros)) == TODOS

    def test_ver_y_buscar_no_se_anuncian(self, empleado, cuatro, anuncios):
        """[CP-1867]"""
        pedir(empleado)
        buscar(empleado, q="00000002", estado="Recibido")

        assert anuncios == []
        assert Pedido.objects.count() == 4
