"""
Pruebas de la pestaña de las consultas de disponibilidad: la lista de las
consultas registradas, la búsqueda por código y el filtro por estado (CU-32,
D-798, D-799, imagen del autor) — Gestión Gama.

Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de
Django, como el navegador, y verifica la página que recibe el usuario y la
lista que muestra.

Fuentes: CU-32, RF-07, RF-20 y las decisiones del autor D-885 a D-888. Las
secciones 47 a 50, el cierre, el análisis y finalizar (CU-34, D-975 a D-984).
Las secciones 52 y 53, la ventana de la consulta y su recorrido completo
(CU-41, D-986 y D-987).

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
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import Consulta
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .test_models import cinco, martillo_y_clavos  # noqa: F401 (fixtures)

URL_CONSULTAS = "proveedores:consultas"
URL_PROVEEDORES = "proveedores:proveedores"
URL_GRAFICO = "proveedores:grafico"
URL_NUEVA = "proveedores:nueva_consulta"
URL_VER_CONSULTA = "proveedores:ver_consulta"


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


@pytest.fixture(autouse=True)
def antes_del_vencimiento():
    """
    La hora de las pruebas: el 14/11/2026 a las 10:00. La pestaña cierra las
    consultas vencidas al abrirse (D-977, D-981): así, las pendientes de estas
    pruebas no vencen. Las que necesitan otra hora la fijan adentro.
    """
    with freeze_time("2026-11-14 13:00"):  # 10:00 en Buenos Aires
        yield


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
        # Los botones del estado se verifican en CP-1869 (D-1006).
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        columnas = re.findall(r"<th[^>]*>\s*(.*?)\s*</th>", encabezado, re.S)
        assert [visible(c) for c in columnas] == [
            "código",
            "fecha y hora",
            "datos de consulta",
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
        assert visible(pendiente).startswith("con-00000003 13/11/2026 16:20 ver consulta")
        # "Ver consulta" abre la ventana de esa consulta (D-986).
        boton = re.search(
            r"<button\b[^>]*>(?:(?!</button>).)*ver consulta\s*</button>", pendiente, re.S
        )
        assert boton, "falta el botón Ver consulta"
        etiqueta = re.match(r"<button\b[^>]*>", boton.group(0)).group(0)
        assert f'hx-get="{reverse(URL_VER_CONSULTA, args=[tres[2].pk])}"' in etiqueta
        assert 'hx-target="#modal-contenedor"' in etiqueta
        assert visible(pendiente).endswith("pendiente —")

        finalizada = fila(respuesta, "CON-00000002")
        assert visible(finalizada).startswith("con-00000002 11/11/2026 10:05 ver consulta")
        assert visible(finalizada).endswith("finalizada ver")
        assert re.search(r"<button\b[^>]*>\s*(<svg.*?</svg>)?\s*ver\s*</button>", finalizada, re.S)

        erronea = fila(respuesta, "CON-00000004")
        assert visible(erronea).startswith("con-00000004 14/11/2026 08:00 ver consulta")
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


# ############################################################################
# 47 a 50. EL CIERRE, EL ANÁLISIS Y FINALIZAR — CU-34, RF-07, D-975 a D-984
# ############################################################################

URL_RESPUESTAS = "proveedores:respuestas_consulta"
URL_FINALIZAR = "proveedores:finalizar_consulta"
URL_APLICAR_FINALIZAR = "proveedores:aplicar_finalizar_consulta"

VENCIDA_A = en_hora(20, 10, 31)


def analisis(cliente, pk):
    """El botón "Ver": la ventana del análisis (pedido de HTMX)."""
    return cliente.get(reverse(URL_RESPUESTAS, args=[pk]), HTTP_HX_REQUEST="true")


def finalizar(cliente, pk):
    return cliente.get(reverse(URL_FINALIZAR, args=[pk]), HTTP_HX_REQUEST="true")


def aplicar_finalizar(cliente, pk):
    return cliente.post(reverse(URL_APLICAR_FINALIZAR, args=[pk]), HTTP_HX_REQUEST="true")


def ofertas_de(respuesta):
    """Las filas de las ofertas: (proveedor, productos disponibles, precio total, marca)."""
    cuerpo = re.search(r"<tbody\b.*?</tbody>", pagina(respuesta), re.S)
    if not cuerpo:
        return []
    filas = []
    for fila_html in re.findall(
        r'<tr\b[^>]*class="[^"]*fila-oferta[^"]*".*?</tr>', cuerpo.group(0), re.S
    ):
        celdas = [visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila_html, re.S)]
        filas.append(celdas)
    return filas


@pytest.fixture
def gerente_usuario(db):
    return crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")


@pytest.fixture
def con_gerente(gerente_usuario):
    otro = Client()
    otro.force_login(gerente_usuario)
    return otro


@pytest.fixture
def respondida(gerente_usuario, martillo_y_clavos, cinco):
    """
    CON-00000001 a los cinco (y a Molina, sin correo), respondida por López,
    Pérez, Aguirre y Sosa (sin nada); Ruiz no respondió; vencida y cerrada.
    """
    from .test_models import (
        OFERTA_AGUIRRE,
        OFERTA_LOPEZ,
        OFERTA_PEREZ,
        SIN_NADA,
        consulta_a,
        responde,
    )

    martillo, clavos = martillo_y_clavos
    proveedores = [cinco[c] for c in ("perez", "lopez", "aguirre", "sosa", "ruiz", "molina")]
    consulta = consulta_a(
        gerente_usuario, proveedores, [(martillo, 20), (clavos, 5)], sin_correo=[cinco["molina"]]
    )
    responde(consulta, cinco["lopez"], OFERTA_LOPEZ)
    responde(consulta, cinco["perez"], OFERTA_PEREZ)
    responde(consulta, cinco["aguirre"], OFERTA_AGUIRRE)
    responde(consulta, cinco["sosa"], SIN_NADA)
    Consulta.cerrar_vencidas(ahora=VENCIDA_A)
    consulta.refresh_from_db()
    assert consulta.estado == "Respondida"
    return consulta


# ---------------------------------------------------------------------------- 47. la pestaña


class TestLaPestanaConElEstadoNuevo:
    def test_la_pestana_cierra_las_vencidas(
        self, con_gerente, gerente_usuario, perez, lopez, martillo_y_clavos, anuncios
    ):
        """[CP-1805]"""
        from .test_models import OFERTA_PEREZ, consulta_a, responde

        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(gerente_usuario, [perez, lopez], [(martillo, 20), (clavos, 5)])
        responde(consulta, perez, OFERTA_PEREZ)

        with freeze_time(VENCIDA_A):
            con_gerente.force_login(gerente_usuario)
            respuesta = pedir(con_gerente)

        assert visible(fila(respuesta, "CON-00000001")).endswith("respondida ver")
        assert "Respuestas de consulta listas" in [a["operacion"] for a in anuncios]

    def test_el_filtro_y_ver_con_respondida(self, con_gerente, gerente_usuario, respondida):
        """[CP-1806]"""
        with freeze_time(VENCIDA_A):
            con_gerente.force_login(gerente_usuario)
            filtrada = buscar(con_gerente, estado="Respondida")
            pantalla = pedir(con_gerente)

        assert codigos(filtrada) == ["CON-00000001"]
        boton = re.search(
            r"<button\b[^>]*>\s*(<svg.*?</svg>)?\s*ver\s*</button>",
            fila(pantalla, "CON-00000001"),
            re.S,
        )
        assert boton and reverse(URL_RESPUESTAS, args=[respondida.pk]) in boton.group(0)


# ---------------------------------------------------------------------------- 48. el análisis


class TestLaVentanaDelAnalisis:
    def test_el_analisis(self, con_gerente, gerente_usuario, respondida):
        """[CP-1807]"""
        with freeze_time(VENCIDA_A):
            con_gerente.force_login(gerente_usuario)
            respuesta = analisis(con_gerente, respondida.pk)

        contenido = texto(respuesta)
        assert "respuestas de la consulta con-00000001" in contenido
        assert "creada el 18/11/2026 a las 10:30 · respondieron 4 de 5 proveedores" in contenido
        filas = ofertas_de(respuesta)
        assert [f[:3] for f in filas] == [
            ["lópez herramientas mejor oferta", "2 de 2", "$ 32.750,00"],
            ["distribuidora pérez s.r.l.", "2 de 2", "$ 34.502,50"],
            ["aguirre hnos.", "1 de 2", "$ 20.000,00"],
        ]
        assert "martillo carpintero (mar001): 20 × $ 1.400,00 = $ 28.000,00" in contenido
        assert "caja de clavos 2 pulgadas (clv001): 5 × $ 950,00 = $ 4.750,00" in contenido
        assert "caja de clavos 2 pulgadas (clv001): no disponible" in contenido
        assert "sin oferta: sosa herramientas" in contenido
        assert "no respondieron: ruiz materiales" in contenido
        assert "no se les pudo enviar el correo: molina hnos." in contenido
        assert re.search(r"<button\b[^>]*>\s*finalizar consulta\s*</button>", pagina(respuesta))
        assert re.search(r"<button\b[^>]*>\s*cerrar\s*</button>", pagina(respuesta))

    def test_sin_el_boton_de_finalizar(
        self, cliente, empleado, con_gerente, gerente_usuario, respondida
    ):
        """[CP-1808]"""
        with freeze_time(VENCIDA_A):
            cliente.force_login(empleado)
            del_empleado = analisis(cliente, respondida.pk)
            respondida.finalizar(gerente_usuario)
            con_gerente.force_login(gerente_usuario)
            finalizada = analisis(con_gerente, respondida.pk)

        for respuesta in (del_empleado, finalizada):
            assert "respuestas de la consulta con-00000001" in texto(respuesta)
            assert "finalizar consulta" not in texto(respuesta)

    def test_sin_ofertas(self, con_gerente, gerente_usuario, perez, lopez, martillo_y_clavos):
        """[CP-1809]"""
        from .test_models import SIN_NADA, consulta_a, responde

        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(gerente_usuario, [perez, lopez], [(martillo, 20), (clavos, 5)])
        responde(consulta, perez, SIN_NADA)
        responde(consulta, lopez, SIN_NADA)

        with freeze_time(en_hora(19, 10)):
            con_gerente.force_login(gerente_usuario)
            respuesta = analisis(con_gerente, consulta.pk)

        contenido = texto(respuesta)
        assert "no hay ofertas para esta consulta." in contenido
        assert ofertas_de(respuesta) == []
        assert "sin oferta: distribuidora pérez s.r.l., lópez herramientas" in contenido
        assert "finalizar consulta" not in contenido

    def test_lo_que_no_se_puede_ver(self, con_gerente, gerente_usuario, client, empleado):
        """[CP-1810]"""
        pendiente = registrada(empleado, 1, "Pendiente", en_hora(13, 16, 20))
        erronea = registrada(empleado, 2, "Errónea", en_hora(14, 8))
        sin_permiso = Client()
        sin_permiso.force_login(
            crear_usuario(
                roles=[rol_sin_permiso("proveedores.ver_proveedores")],
                correo_usuario="cajero@gama.com",
            )
        )

        assert "no tiene acceso a los proveedores." in texto(analisis(sin_permiso, pendiente.pk))
        assert client.get(reverse(URL_RESPUESTAS, args=[pendiente.pk])).url.startswith(
            reverse("usuarios:login")
        )
        assert "la consulta no existe." in texto(analisis(con_gerente, 999999))
        for consulta in (pendiente, erronea):
            assert "la consulta todavía no tiene respuestas para analizar." in texto(
                analisis(con_gerente, consulta.pk)
            )


# ---------------------------------------------------------------------------- 49. finalizar


class TestFinalizarDesdeLaPantalla:
    def test_finalizar(self, con_gerente, gerente_usuario, cliente, empleado, respondida, anuncios):
        """[CP-1811]"""
        with freeze_time(VENCIDA_A):
            con_gerente.force_login(gerente_usuario)
            confirmacion = finalizar(con_gerente, respondida.pk)
            assert (
                "¿está seguro de que quiere finalizar la consulta con-00000001? no se va a "
                "realizar ningún pedido."
            ) in texto(confirmacion)
            respondida.refresh_from_db()
            assert respondida.estado == "Respondida"

            respuesta = aplicar_finalizar(con_gerente, respondida.pk)
            assert respuesta.headers.get("HX-Refresh") == "true"
            assert 'consulta "con-00000001" finalizada con éxito.' in texto(pedir(con_gerente))
            respondida.refresh_from_db()
            assert respondida.estado == "Finalizada"
            assert "Consulta finalizada" in [a["operacion"] for a in anuncios]

            otra_vez = aplicar_finalizar(con_gerente, respondida.pk)
            assert "la consulta ya no se puede finalizar: no está respondida." in texto(otra_vez)

    def test_una_falla_inesperada_al_finalizar(
        self, con_gerente, gerente_usuario, respondida, anuncios
    ):
        """[CP-1813]"""
        from unittest.mock import patch

        from django.db import DatabaseError

        with freeze_time(VENCIDA_A):
            con_gerente.force_login(gerente_usuario)
            with patch.object(Consulta, "save", side_effect=DatabaseError("sin conexión")):
                respuesta = aplicar_finalizar(con_gerente, respondida.pk)

            assert respuesta.headers.get("HX-Refresh") == "true"
            assert "no se pudo finalizar la consulta." in texto(pedir(con_gerente))
        respondida.refresh_from_db()
        assert respondida.estado == "Respondida"
        assert [
            (a["detalle"], a["exito"], a["error"])
            for a in anuncios
            if a["operacion"] == "Consulta finalizada"
        ] == [("CON-00000001", False, "sin conexión")]

    def test_el_empleado_no_puede_finalizar(self, cliente, empleado, respondida):
        """[CP-1811] paso 4"""
        with freeze_time(VENCIDA_A):
            cliente.force_login(empleado)
            for respuesta in (
                finalizar(cliente, respondida.pk),
                aplicar_finalizar(cliente, respondida.pk),
            ):
                assert "no tiene acceso para realizar consultas de disponibilidad." in texto(
                    respuesta
                )
        respondida.refresh_from_db()
        assert respondida.estado == "Respondida"


# ---------------------------------------------------------------------------- 50. el recorrido


class TestElRecorridoDeLaComparacion:
    def test_recorrido_completo_de_la_comparacion_de_respuestas(
        self,
        con_gerente,
        gerente_usuario,
        perez,
        lopez,
        martillo_y_clavos,
        anuncios,
        settings,
        django_capture_on_commit_callbacks,
    ):
        """[CP-1812]"""
        from django.core import mail

        from .test_vistas_consulta_manual import (
            ENLACE,
            URL_CONFIRMAR as URL_CONFIRMAR_CONSULTA,
            URL_NUEVA as URL_NUEVA_CONSULTA,
            URL_PRODUCTOS,
            aplicar as aplicar_consulta,
            datos as datos_consulta_manual,
            pedido,
        )
        from .test_vistas_respuesta import (
            URL_APLICAR as URL_APLICAR_RESPUESTA,
            datos as datos_respuesta,
        )

        settings.URL_DEL_SISTEMA = "http://gama.prueba"
        mail.outbox.clear()
        martillo, clavos = martillo_y_clavos
        lista = datos_consulta_manual([perez, lopez], [(martillo, 20), (clavos, 5)])

        # Paso 1: el gerente hace la consulta por sus ventanas.
        with freeze_time(en_hora(18, 10, 30)):
            con_gerente.force_login(gerente_usuario)
            pedido(con_gerente, URL_NUEVA_CONSULTA)
            pedido(con_gerente, URL_PRODUCTOS, datos_consulta_manual([perez, lopez]))
            pedido(con_gerente, URL_CONFIRMAR_CONSULTA, lista)
            with django_capture_on_commit_callbacks(execute=True):
                aplicar_consulta(con_gerente, lista)
        consulta = Consulta.objects.get()

        # Paso 2: los dos responden por los enlaces de sus correos.
        enlaces = {
            c.to[0]: ENLACE.search(c.body).group(1)
            for c in mail.outbox
            if c.subject.startswith("Consulta de disponibilidad")
        }
        proveedor = Client()
        respuestas = {
            "ventas@perez.com.ar": datos_respuesta(
                {"MAR001": "si", "CLV001": "si"}, {"MAR001": "1500.00", "CLV001": "900.50"}
            ),
            "contacto@lopez.com": datos_respuesta(
                {"MAR001": "si", "CLV001": "si"}, {"MAR001": "1400.00", "CLV001": "950.00"}
            ),
        }
        with freeze_time(en_hora(19, 9)), django_capture_on_commit_callbacks(execute=True):
            for correo, datos in respuestas.items():
                proveedor.post(
                    reverse(URL_APLICAR_RESPUESTA, args=[enlaces[correo]]),
                    datos,
                    HTTP_HX_REQUEST="true",
                )
        consulta.refresh_from_db()
        assert consulta.estado == "Respondida"
        assert "Respuestas de consulta listas" in [a["operacion"] for a in anuncios]
        assert [
            c.to for c in mail.outbox if c.subject == "Respuestas de la consulta CON-00000001"
        ] == [["gerente@gama.com"]]

        # Paso 3: la pestaña y el análisis.
        with freeze_time(en_hora(19, 10)):
            con_gerente.force_login(gerente_usuario)
            assert visible(fila(pedir(con_gerente), "CON-00000001")).endswith("respondida ver")
            ventana = analisis(con_gerente, consulta.pk)
            assert ofertas_de(ventana)[0][0] == "lópez herramientas mejor oferta"

            # Paso 4: finalizar.
            finalizar(con_gerente, consulta.pk)
            aplicar_finalizar(con_gerente, consulta.pk)
        consulta.refresh_from_db()
        assert consulta.estado == "Finalizada"


# ############################################################################
# 52 y 53. LA VENTANA DE LA CONSULTA — CU-41, RF-09, RF-10, D-986, D-987
# ############################################################################


def ver_consulta(cliente, pk):
    """El botón "Ver consulta": la ventana de la consulta (pedido de HTMX)."""
    return cliente.get(reverse(URL_VER_CONSULTA, args=[pk]), HTTP_HX_REQUEST="true")


@pytest.fixture
def gabriela(db):
    """La gerente Gabriela Gómez (gerente@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


# ---------------------------------------------------------------------------- 52. la ventana


class TestLaVentanaDeLaConsulta:
    def test_la_consulta_manual(
        self, cliente, empleado, gabriela, cinco, martillo_y_clavos, anuncios
    ):
        """[CP-1819]"""
        from .test_models import OFERTA_AGUIRRE, OFERTA_PEREZ, consulta_a
        from .test_vistas_proveedores import botones, en_orden, responde_a_las, tiene_cerrar

        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(
            gabriela,
            [cinco["perez"], cinco["lopez"], cinco["molina"], cinco["aguirre"]],
            [(martillo, 20), (clavos, 5)],
            sin_correo=[cinco["molina"]],
        )
        Consulta.objects.filter(pk=consulta.pk).update(
            mensaje="Necesitamos reponer para el fin de semana"
        )
        responde_a_las(consulta, cinco["perez"], OFERTA_PEREZ, en_hora(19, 8))
        responde_a_las(consulta, cinco["aguirre"], OFERTA_AGUIRRE, en_hora(19, 8, 30))

        with freeze_time(en_hora(19, 9)):
            cliente.force_login(empleado)
            respuesta = ver_consulta(cliente, consulta.pk)

        en_orden(
            texto(respuesta),
            "consulta con-00000001",
            "creada el 18/11/2026 a las 10:30 por gabriela gómez",
            "estado: pendiente",
            "vencimiento: 20/11/2026 10:30",
            "mensaje: necesitamos reponer para el fin de semana",
            "productos consultados",
            "producto",
            "cantidad",
            "caja de clavos 2 pulgadas (clv001) 5",
            "martillo carpintero (mar001) 20",
            "proveedores consultados",
            "proveedor",
            "respuesta",
            "aguirre hnos. respondió el 19/11/2026 a las 08:30",
            "distribuidora pérez s.r.l. respondió el 19/11/2026 a las 08:00",
            "lópez herramientas sin responder",
            "molina hnos. no se le pudo enviar el correo",
        )
        contenido = pagina(respuesta)
        assert tiene_cerrar(contenido)
        assert len(botones(contenido)) == 2  # solo la X y "Cerrar"
        assert anuncios == []

    def test_la_consulta_automatica(self, cliente, empleado, lopez, martillo_y_clavos):
        """[CP-1820]"""
        from .test_models import consulta_a
        from .test_vistas_proveedores import con_fechas, en_orden

        _, clavos = martillo_y_clavos
        consulta = con_fechas(
            consulta_a(None, [lopez], [(clavos, 10)], numero=2, automatica=True),
            en_hora(19, 7),
        )

        with freeze_time(en_hora(19, 9)):
            cliente.force_login(empleado)
            visto = texto(ver_consulta(cliente, consulta.pk))

        en_orden(
            visto,
            "consulta con-00000002",
            "creada el 19/11/2026 a las 07:00 (automática)",
            "estado: pendiente",
            "vencimiento: 21/11/2026 07:00",
            "caja de clavos 2 pulgadas (clv001) 10",
            "lópez herramientas sin responder",
        )
        assert "mensaje:" not in visto

    def test_la_ventana_cierra_las_vencidas(
        self, con_gerente, gerente_usuario, perez, lopez, martillo_y_clavos, anuncios
    ):
        """[CP-1821]"""
        from .test_models import OFERTA_PEREZ, consulta_a
        from .test_vistas_proveedores import botones, con_fechas, responde_a_las, tiene_cerrar

        martillo, clavos = martillo_y_clavos
        consulta = con_fechas(
            consulta_a(gerente_usuario, [perez, lopez], [(martillo, 20), (clavos, 5)]),
            en_hora(17, 8),
        )
        responde_a_las(consulta, perez, OFERTA_PEREZ, en_hora(18, 10))

        with freeze_time(en_hora(19, 9)):
            con_gerente.force_login(gerente_usuario)
            respuesta = ver_consulta(con_gerente, consulta.pk)

        assert "estado: respondida" in texto(respuesta)
        assert "Respuestas de consulta listas" in [a["operacion"] for a in anuncios]
        contenido = pagina(respuesta)
        assert tiene_cerrar(contenido)
        assert len(botones(contenido)) == 2  # ni el análisis ni "Finalizar consulta"

    def test_lo_que_no_se_puede_ver(self, cliente, gerente_usuario):
        """[CP-1822]"""
        consulta = registrada(gerente_usuario, 1, "Pendiente", en_hora(13, 16, 20))
        sin_permiso = Client()
        sin_permiso.force_login(
            crear_usuario(
                roles=[rol_sin_permiso("proveedores.ver_proveedores")],
                correo_usuario="cajero@gama.com",
            )
        )

        assert "no tiene acceso a los proveedores." in texto(ver_consulta(sin_permiso, consulta.pk))
        assert (
            Client()
            .get(reverse(URL_VER_CONSULTA, args=[consulta.pk]))
            .url.startswith(reverse("usuarios:login"))
        )
        assert "la consulta no existe." in texto(ver_consulta(cliente, 999999))


# ---------------------------------------------------------------------------- 53. el recorrido


class TestElRecorridoDeLaConsulta:
    def test_recorrido_completo_de_la_consulta_de_una_consulta_de_disponibilidad(
        self,
        cliente,
        empleado,
        gabriela,
        perez,
        lopez,
        martillo_y_clavos,
        settings,
        django_capture_on_commit_callbacks,
    ):
        """[CP-1824]"""
        from django.core import mail

        from .test_vistas_consulta_manual import ENLACE
        from .test_vistas_consulta_manual import URL_CONFIRMAR as URL_CONFIRMAR_CONSULTA
        from .test_vistas_consulta_manual import URL_NUEVA as URL_NUEVA_CONSULTA
        from .test_vistas_consulta_manual import URL_PRODUCTOS
        from .test_vistas_consulta_manual import aplicar as aplicar_consulta
        from .test_vistas_consulta_manual import datos as datos_consulta_manual
        from .test_vistas_consulta_manual import pedido
        from .test_vistas_proveedores import en_orden
        from .test_vistas_respuesta import URL_APLICAR as URL_APLICAR_RESPUESTA
        from .test_vistas_respuesta import datos as datos_respuesta

        settings.URL_DEL_SISTEMA = "http://gama.prueba"
        mail.outbox.clear()
        martillo, clavos = martillo_y_clavos
        gerente = Client()
        mensaje = "Necesitamos reponer para el fin de semana"
        lista = datos_consulta_manual([perez, lopez], [(martillo, 20), (clavos, 5)], mensaje)

        # Paso 1: el gerente hace la consulta por sus ventanas.
        with freeze_time(en_hora(18, 10, 30)):
            gerente.force_login(gabriela)
            pedido(gerente, URL_NUEVA_CONSULTA)
            pedido(gerente, URL_PRODUCTOS, datos_consulta_manual([perez, lopez]))
            pedido(gerente, URL_CONFIRMAR_CONSULTA, lista)
            with django_capture_on_commit_callbacks(execute=True):
                aplicar_consulta(gerente, lista)

        # Paso 2: López responde por el enlace de su correo.
        enlace = next(
            ENLACE.search(c.body).group(1)
            for c in mail.outbox
            if c.to == ["contacto@lopez.com"] and c.subject.startswith("Consulta de disponibilidad")
        )
        with freeze_time(en_hora(19, 9)), django_capture_on_commit_callbacks(execute=True):
            Client().post(
                reverse(URL_APLICAR_RESPUESTA, args=[enlace]),
                datos_respuesta(
                    {"MAR001": "si", "CLV001": "si"}, {"MAR001": "1400.00", "CLV001": "950.00"}
                ),
                HTTP_HX_REQUEST="true",
            )

        # Paso 3: el empleado abre la pestaña de las consultas y toca "Ver consulta".
        with freeze_time(en_hora(19, 9, 10)):
            cliente.force_login(empleado)
            boton = re.search(
                r"<button\b[^>]*>(?:(?!</button>).)*ver consulta\s*</button>",
                fila(pedir(cliente), "CON-00000001"),
                re.S,
            )
            direccion = re.search(r'hx-get="([^"]+)"', boton.group(0)).group(1)
            visto = texto(cliente.get(direccion, HTTP_HX_REQUEST="true"))

        en_orden(
            visto,
            "consulta con-00000001",
            "creada el 18/11/2026 a las 10:30 por gabriela gómez",
            "estado: pendiente",
            f"mensaje: {mensaje.lower()}",
            "caja de clavos 2 pulgadas (clv001) 5",
            "martillo carpintero (mar001) 20",
            "distribuidora pérez s.r.l. sin responder",
            "lópez herramientas respondió el 19/11/2026 a las 09:00",
        )


def botones_del_estado(contenido):
    """Los botones de opción del estado: (valor, rótulo, marcado), en orden."""
    return [
        (valor, rotulo.strip(), "checked" in etiqueta)
        for etiqueta, valor, rotulo in re.findall(
            r'(<input\b[^>]*type="radio"[^>]*name="estado"[^>]*value="([^"]*)"[^>]*>).*?'
            r'<span class="texto">(.*?)</span>',
            contenido,
            re.S,
        )
    ]


# ############################################################################
# 54. EL FILTRO DE ESTADO CON BOTONES — D-1006
# ############################################################################


class TestElFiltroDeEstadoConBotones:
    def test_los_botones_del_filtro_de_estado(self, cliente, tres):
        """[CP-1869]"""
        contenido = pagina(pedir(cliente))

        assert not re.search(r'<select\b[^>]*name="estado"', contenido)
        assert botones_del_estado(contenido) == [
            ("", "todas", True),
            ("pendiente", "pendientes", False),
            ("respondida", "respondidas", False),
            ("finalizada", "finalizadas", False),
            ("errónea", "erróneas", False),
        ]
        assert contenido.index('name="q"') < contenido.index('type="radio"')
        assert re.search(r"<button\b[^>]*>\s*limpiar filtros\s*</button>", contenido)

        filtrada = pedir(cliente, estado="Finalizada")
        marcados = [valor for valor, _, marcado in botones_del_estado(pagina(filtrada)) if marcado]
        assert marcados == ["finalizada"]
        assert codigos(filtrada) == ["CON-00000002", "CON-00000001"]
