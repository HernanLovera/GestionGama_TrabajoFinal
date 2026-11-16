"""
Pruebas de la pestaña de las consultas de disponibilidad: la lista de las
consultas registradas, la búsqueda por código y el filtro por estado (CU-32,
D-798, D-799, imagen del autor) — Gestión Gama.

Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de
Django, como el navegador, y verifica la página que recibe el usuario y la
lista que muestra.

Fuentes: CU-32, RF-07, RF-20 y las decisiones del autor D-885 a D-888.

Los permisos no se simulan: el empleado tiene el permiso de ver los
proveedores y no el de realizar consultas; el gerente tiene los dos. Las
consultas se guardan directamente en la base: la pantalla solo las muestra.
"""

import html
import re
from datetime import datetime, timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import Consulta
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

URL_CONSULTAS = "proveedores:consultas"
URL_PROVEEDORES = "proveedores:proveedores"
URL_GRAFICO = "proveedores:grafico"
URL_NUEVA = "proveedores:nueva_consulta"


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, **parametros):
    """La pantalla completa, como al entrar por la pestaña."""
    return cliente.get(reverse(URL_CONSULTAS), parametros)


def buscar(cliente, **parametros):
    """Solo la tabla, como al buscar o filtrar desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(URL_CONSULTAS), parametros, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def sin_menu(contenido):
    return re.sub(r"<aside\b.*?</aside>", "", contenido, flags=re.S)


def pestana(contenido, url, rotulo):
    encontrada = re.search(
        rf'<a\b[^>]*href="{re.escape(url)}"[^>]*>\s*{re.escape(rotulo)}\s*</a>', contenido
    )
    return encontrada.group(0) if encontrada else None


def codigos(respuesta):
    """Los códigos de las consultas que muestra la pantalla (la página actual), en orden."""
    return [consulta.cod_consulta for consulta in respuesta.context["consultas"]]


def fila(respuesta, codigo):
    """La fila de la tabla de la consulta con ese código."""
    filas = re.findall(r"<tr\b.*?</tr>", pagina(respuesta), re.S)
    return next(f for f in filas if codigo.lower() in f)


def en_hora(dia, hora, minuto=0):
    return timezone.make_aware(datetime(2026, 11, dia, hora, minuto))


def registrada(usuario, numero, estado="Pendiente", creada=None, automatica=False):
    """Guarda directamente en la base la consulta CON-<numero>, creada a esa hora."""
    creada = creada or en_hora(10, 9)
    return Consulta.objects.create(
        cod_consulta=f"CON-{numero:08d}",
        usuario=None if automatica else usuario,
        es_automatica=automatica,
        fecha_hora_creacion=creada,
        fecha_hora_expiracion=creada + timedelta(hours=48),
        mensaje="" if automatica else "Necesitamos reponer stock.",
        estado=estado,
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def empleado(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, empleado):
    """Una sesión del empleado: ve los proveedores, pero no realiza consultas."""
    client.force_login(empleado)
    return client


@pytest.fixture
def gerente(db):
    otro = Client()
    otro.force_login(crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="g@gama.com"))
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
def tres(empleado):
    """
    Las consultas de la imagen del autor: CON-00000001 (06/11/2026 09:12,
    finalizada), CON-00000002 (11/11/2026 10:05, finalizada) y CON-00000003
    (13/11/2026 16:20, pendiente); y una automática, CON-00000004 (14/11/2026
    08:00, errónea).
    """
    return [
        registrada(empleado, 1, "Finalizada", en_hora(6, 9, 12)),
        registrada(empleado, 2, "Finalizada", en_hora(11, 10, 5)),
        registrada(empleado, 3, "Pendiente", en_hora(13, 16, 20)),
        registrada(empleado, 4, "Errónea", en_hora(14, 8), automatica=True),
    ]


# ############################################################################
# 13. LA PESTAÑA DE LAS CONSULTAS — D-798, D-799, D-885
# ############################################################################


class TestElAcceso:
    def test_sin_sesion(self, client, db):
        """[CP-1580] paso 1"""
        assert pedir(client).url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_los_proveedores(self, tres):
        """[CP-1580] paso 2"""
        otro = Client()
        otro.force_login(crear_usuario(roles=[rol_sin_permiso("proveedores.ver_proveedores")]))

        contenido = pagina(pedir(otro))

        assert "no tiene acceso" in contenido
        assert "con-00000003" not in contenido


class TestLaPantalla:
    def test_las_pestanas(self, cliente, tres):
        """[CP-1581] paso 1"""
        contenido = sin_menu(pagina(pedir(cliente)))

        actual = pestana(contenido, reverse(URL_CONSULTAS), "consultas de disponibilidad")
        assert actual is not None
        assert re.search(r'class="[^"]*\bactiva\b', actual)
        assert 'aria-selected="true"' in actual
        for url, rotulo in ((URL_PROVEEDORES, "proveedores"), (URL_GRAFICO, "gráfico precios")):
            otra = pestana(contenido, reverse(url), rotulo)
            assert otra is not None, rotulo
            assert 'aria-selected="false"' in otra

    def test_la_barra_y_las_columnas(self, cliente, tres):
        """[CP-1581] paso 2"""
        contenido = pagina(pedir(cliente))

        assert 'placeholder="buscar consulta"' in contenido
        selector = re.search(r'<select\b[^>]*name="estado".*?</select>', contenido, re.S)
        assert selector, "falta el filtro del estado"
        opciones = re.findall(
            r'<option value="([^"]*)"[^>]*>\s*(.*?)\s*</option>', selector.group(0)
        )
        assert [(valor, html.unescape(rotulo)) for valor, rotulo in opciones] == [
            ("", "estado: todos"),
            ("pendiente", "pendiente"),
            ("finalizada", "finalizada"),
            ("errónea", "errónea"),
        ]
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        columnas = re.findall(r"<th[^>]*>\s*(.*?)\s*</th>", encabezado, re.S)
        assert [visible(c) for c in columnas] == [
            "código",
            "fecha y hora",
            "proveedores",
            "estado",
            "respuesta",
        ]

    def test_sin_el_boton_de_la_consulta(self, gerente, tres):
        """[CP-1581] paso 3"""
        # El botón de la consulta nueva está solo en la pestaña de proveedores (D-888).
        assert reverse(URL_NUEVA) not in pagina(pedir(gerente))


class TestLaLista:
    def test_todas_de_la_mas_nueva_a_la_mas_vieja(self, cliente, tres):
        """[CP-1582] paso 1"""
        assert codigos(pedir(cliente)) == [
            "CON-00000004",
            "CON-00000003",
            "CON-00000002",
            "CON-00000001",
        ]

    def test_los_datos_de_cada_fila(self, cliente, tres):
        """[CP-1582] pasos 2 a 4"""
        respuesta = pedir(cliente)

        pendiente = fila(respuesta, "CON-00000003")
        assert visible(pendiente).startswith("con-00000003 13/11/2026 16:20 ver proveedores")
        assert re.search(r"<button\b[^>]*>.*?ver proveedores.*?</button>", pendiente, re.S)
        assert visible(pendiente).endswith("pendiente —")

        finalizada = fila(respuesta, "CON-00000002")
        assert visible(finalizada).startswith("con-00000002 11/11/2026 10:05 ver proveedores")
        assert visible(finalizada).endswith("finalizada ver")
        assert re.search(r"<button\b[^>]*>\s*(<svg.*?</svg>)?\s*ver\s*</button>", finalizada, re.S)

        erronea = fila(respuesta, "CON-00000004")
        assert visible(erronea).startswith("con-00000004 14/11/2026 08:00 ver proveedores")
        assert visible(erronea).endswith("errónea —")

    def test_quince_por_pagina(self, cliente, empleado):
        """[CP-1583] pasos 1 y 2"""
        for numero in range(1, 17):
            registrada(empleado, numero, creada=en_hora(1, 8) + timedelta(hours=numero))

        primera = pedir(cliente)
        segunda = pedir(cliente, page=2)

        assert codigos(primera) == [f"CON-{n:08d}" for n in range(16, 1, -1)]
        assert codigos(segunda) == ["CON-00000001"]
        assert primera.context["total_resultados"] == 16
        assert "16 consultas" in texto(primera)

    @pytest.mark.parametrize("pedido", [buscar, pedir], ids=["al_buscar", "pantalla_completa"])
    def test_total_en_singular(self, cliente, tres, pedido):
        """[CP-1583] paso 3"""
        contenido = texto(pedido(cliente, q="00000002"))

        assert "1 consulta" in contenido
        assert "1 consultas" not in contenido

    def test_sin_consultas(self, cliente, db):
        """[CP-1584] paso 1"""
        assert "no hay consultas registradas." in texto(pedir(cliente))

    def test_sin_resultados(self, cliente, tres):
        """[CP-1584] paso 2"""
        respuesta = buscar(cliente, q="999")

        assert codigos(respuesta) == []
        assert respuesta.context["total_resultados"] == 0
        assert "no se encontraron consultas que coincidan con la búsqueda." in texto(respuesta)
        assert "no hay consultas registradas." not in texto(respuesta)


# ############################################################################
# 14. LA BÚSQUEDA Y EL FILTRO — D-886
# ############################################################################


class TestLaBusqueda:
    @pytest.mark.parametrize(
        "q, esperados",
        [
            ("00000002", ["CON-00000002"]),
            ("con-00000002", ["CON-00000002"]),
            ("  CON-0000000  ", ["CON-00000004", "CON-00000003", "CON-00000002", "CON-00000001"]),
            ("", ["CON-00000004", "CON-00000003", "CON-00000002", "CON-00000001"]),
            ("reponer", []),
        ],
        ids=["parte", "minusculas", "espacios", "sin-texto", "otro-dato"],
    )
    def test_por_codigo(self, cliente, tres, q, esperados):
        """[CP-1585] pasos 1 a 5"""
        assert codigos(buscar(cliente, q=q)) == esperados

    def test_solo_la_tabla(self, cliente, tres):
        """[CP-1585] paso 6"""
        contenido = pagina(buscar(cliente, q="00000003"))

        assert "<aside" not in contenido
        assert 'class="pestanas"' not in contenido
        assert "con-00000003" in contenido
        # El contador del encabezado, marcado para reemplazar al de la pantalla.
        contador = re.search(
            r'<span [^>]*id="contador-consultas"[^>]*>(.*?)</span>', contenido, re.S
        )
        assert contador, "la respuesta no trae el contador del encabezado"
        assert 'hx-swap-oob="true"' in contador.group(0)
        assert contador.group(1).split() == ["1", "consulta"]

    @pytest.mark.parametrize(
        "estado, esperados",
        [
            ("Pendiente", ["CON-00000003"]),
            ("Finalizada", ["CON-00000002", "CON-00000001"]),
            ("Errónea", ["CON-00000004"]),
            ("", ["CON-00000004", "CON-00000003", "CON-00000002", "CON-00000001"]),
        ],
    )
    def test_por_estado(self, cliente, tres, estado, esperados):
        """[CP-1586] pasos 1 a 4"""
        assert codigos(buscar(cliente, estado=estado)) == esperados

    def test_codigo_y_estado_juntos(self, cliente, tres):
        """[CP-1586] paso 5"""
        assert codigos(buscar(cliente, q="00000002", estado="Finalizada")) == ["CON-00000002"]
        assert codigos(buscar(cliente, q="00000002", estado="Pendiente")) == []

    def test_las_paginas_llevan_los_filtros(self, cliente, empleado):
        """[CP-1586] paso 6"""
        for numero in range(1, 17):
            registrada(empleado, numero, "Finalizada", en_hora(1, 8) + timedelta(hours=numero))

        contenido = pagina(pedir(cliente, q="  con  ", estado="Finalizada"))

        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', contenido)
        assert enlaces
        for enlace in enlaces:
            parametros = html.unescape(enlace)
            assert "q=con" in parametros and "estado=finalizada" in parametros

    @pytest.mark.parametrize(
        "parametros",
        [{"q": "con-0000\x000003"}, {"estado": "Cancelada"}, {"estado": "\x00"}],
        ids=["busqueda-nula", "estado-desconocido", "estado-nulo"],
    )
    def test_valores_que_no_se_pueden_validar(self, cliente, tres, parametros):
        """[CP-1587]"""
        assert codigos(pedir(cliente, **parametros)) == [
            "CON-00000004",
            "CON-00000003",
            "CON-00000002",
            "CON-00000001",
        ]

    def test_ver_y_buscar_no_se_anuncian(self, cliente, tres, anuncios):
        """[CP-1588]"""
        pedir(cliente)
        buscar(cliente, q="00000002", estado="Finalizada")

        assert anuncios == []


# ############################################################################
# 15. EL BOTÓN DE LA CONSULTA EN LA PESTAÑA DE PROVEEDORES — D-888
# ############################################################################


class TestElBotonDeLaConsulta:
    def test_con_el_permiso(self, gerente):
        """[CP-1589] paso 1"""
        contenido = pagina(gerente.get(reverse(URL_PROVEEDORES)))

        boton = re.search(
            r"<button\b[^>]*>(?:(?!</button>).)*consulta de disponibilidad\s*</button>",
            contenido,
            re.S,
        )
        assert boton, "falta el botón de la consulta"
        etiqueta = re.match(r"<button\b[^>]*>", boton.group(0)).group(0)
        assert f'hx-get="{reverse(URL_NUEVA)}"' in etiqueta
        assert 'hx-target="#modal-contenedor"' in etiqueta
        assert 'hx-push-url="false"' in etiqueta

    def test_sin_el_permiso(self, cliente):
        """[CP-1589] paso 2"""
        contenido = pagina(cliente.get(reverse(URL_PROVEEDORES)))

        assert not re.search(
            r"<button\b[^>]*>(?:(?!</button>).)*consulta de disponibilidad\s*</button>",
            contenido,
            re.S,
        )
        assert reverse(URL_NUEVA) not in contenido
