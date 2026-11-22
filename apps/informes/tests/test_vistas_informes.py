"""
Pruebas de la pantalla de informes (pasos 7 y 8 de informes) — Gestión Gama.

Pruebas de integración: piden la pantalla con el cliente de pruebas de Django,
como lo haría el navegador (los filtros y la ventana del informe, como los pide
HTMX), y verifican lo que recibe el gerente. Los informes se guardan
directamente en la base, con un PDF de prueba en una carpeta temporal.

Fuentes: CU-56 a CU-59, RF-17 y las decisiones del autor D-1106 a D-1114
(docs/Informes/pruebas/PRUEBAS_informes_pantalla.md), con D-1050.

Los nombres nuevos: las direcciones informes:informes (la pantalla),
informes:ver_informe (la ventana), informes:pdf_informe (el PDF para mostrar)
e informes:descargar_informe (la descarga); los parámetros q, fecha y page; y
los datos de la pantalla informes y total_resultados.
"""

import re
from datetime import date

import pytest
from django.urls import reverse
from freezegun import freeze_time

from apps.informes.models import InformeVenta
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import en_hora, guardar_informe, manual

SIN_ACCESO = "No tiene acceso a los informes."
SIN_INFORMES = "Todavía no hay informes."
SIN_RESULTADOS = "No se encontraron informes."
NO_MUESTRA = "Su navegador no puede mostrar el informe aquí: use el botón Descargar."
CONTENIDO_PDF = b"%PDF-1.7 informe de prueba"


# ---------------------------------------------------------------------------- ayudas


def pantalla(client, **parametros):
    return client.get(reverse("informes:informes"), parametros)


def filtrar(client, **parametros):
    """Filtra o busca desde la pantalla, como lo hace HTMX."""
    return client.get(reverse("informes:informes"), parametros, HTTP_HX_REQUEST="true")


def ventana(client, informe):
    """La ventana del informe, como la pide "Ver"."""
    return client.get(reverse("informes:ver_informe", args=[informe.pk]), HTTP_HX_REQUEST="true")


def texto(respuesta):
    return respuesta.content.decode()


def limpio(fragmento):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragmento)).strip()


def menu(contenido):
    encontrado = re.search(r"<aside\b.*?</aside>", contenido, re.S)
    return encontrado.group(0) if encontrado else ""


def boton_informes(contenido):
    """El enlace "Informes" del menú lateral, o None si no está."""
    for enlace in re.findall(r"<a\b[^>]*>(?:(?!</a>).)*</a>", menu(contenido), re.S):
        if re.search(r">\s*Informes\s*<", enlace):
            return enlace
    return None


def filas(contenido):
    """Las filas de la tabla de informes, con el texto de cada celda."""
    cuerpo = contenido[contenido.index("<tbody") : contenido.index("</tbody>")]
    return [
        [limpio(celda) for celda in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)]
        for fila in re.findall(r"<tr\b[^>]*>(.*?)</tr>", cuerpo, re.S)
    ]


def codigos(respuesta):
    return [informe.cod_informe for informe in respuesta.context["informes"]]


def con_pdf(informe, archivos):
    """Guarda en la carpeta temporal el PDF de prueba del informe."""
    ruta = archivos / informe.archivo.name
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(CONTENIDO_PDF)
    return informe


def mes(numero, anio=2026):
    """El primer y el último día del mes."""
    siguiente = date(anio + numero // 12, numero % 12 + 1, 1)
    return {
        "periodo_desde": date(anio, numero, 1),
        "periodo_hasta": date.fromordinal(siguiente.toordinal() - 1),
    }


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def navegador(client, gerente):
    """El navegador con la sesión de la gerente."""
    client.force_login(gerente)
    return client


@pytest.fixture
def tres_informes(gerente, archivos_temporales):
    """Los informes de CP-2019, con su PDF."""
    return [
        con_pdf(
            guardar_informe(1, fecha_hora_creacion=en_hora(1, 10, 0, 10), **mes(9)),
            archivos_temporales,
        ),
        con_pdf(
            guardar_informe(2, fecha_hora_creacion=en_hora(1, 11, 0, 10), **mes(10)),
            archivos_temporales,
        ),
        con_pdf(
            guardar_informe(
                3,
                **manual(gerente),
                periodo_desde=date(2026, 5, 1),
                periodo_hasta=date(2026, 10, 31),
            ),
            archivos_temporales,
        ),
    ]


@pytest.fixture
def informes_por_fecha(gerente):
    """Los informes de CP-2024, creados en los bordes del 01/11/2026."""
    return [
        guardar_informe(1, fecha_hora_creacion=en_hora(31, 10, 23, 59), **mes(9)),
        guardar_informe(2, fecha_hora_creacion=en_hora(1, 11, 0, 0), **mes(10)),
        guardar_informe(
            3,
            **dict(manual(gerente), fecha_hora_creacion=en_hora(1, 11, 23, 59)),
            periodo_desde=date(2026, 5, 1),
            periodo_hasta=date(2026, 10, 31),
        ),
        guardar_informe(
            4,
            **dict(manual(gerente), fecha_hora_creacion=en_hora(2, 11, 0, 0)),
            periodo_desde=date(2026, 6, 1),
            periodo_hasta=date(2026, 10, 31),
        ),
    ]


# ############################################################################
# 1. LA PANTALLA — D-1106, D-1107, D-1113
# ############################################################################


@pytest.mark.django_db
class TestLaPantalla:
    def test_solo_el_gerente_entra(self, client, gerente, archivos_temporales):
        """[CP-2018]"""
        informe = con_pdf(guardar_informe(1), archivos_temporales)

        client.force_login(gerente)
        boton = boton_informes(texto(client.get(reverse("inventario:inventario"))))
        assert boton is not None
        assert f'href="{reverse("informes:informes")}"' in boton

        # Un empleado con todos los permisos de los otros módulos.
        todos = Rol.crear("Encargado general", "Tiene todos los permisos.", Permiso.objects.all())
        empleado = crear_usuario(roles=[todos], correo_usuario="cajero1@gama.com")
        client.force_login(empleado)
        assert boton_informes(texto(client.get(reverse("inventario:inventario")))) is None
        for respuesta in (
            pantalla(client),
            filtrar(client, q="INF"),
            ventana(client, informe),
            client.get(reverse("informes:pdf_informe", args=[informe.pk])),
            client.get(reverse("informes:descargar_informe", args=[informe.pk])),
        ):
            assert SIN_ACCESO in texto(respuesta)
            assert "INF-00000001" not in texto(respuesta)
            assert respuesta.get("Content-Type", "").startswith("text/html")

    def test_la_lista_de_informes(self, navegador, tres_informes):
        """[CP-2019]"""
        respuesta = pantalla(navegador)
        contenido = texto(respuesta)

        cabecera = contenido[contenido.index("<thead") : contenido.index("</thead>")]
        for columna in (
            "Código",
            "Tipo",
            "Período",
            "Fecha de creación",
            "Hora de creación",
            "Generado por",
        ):
            assert columna in cabecera
        assert [fila[:6] for fila in filas(contenido)] == [
            [
                "INF-00000003",
                "A pedido",
                "Mayo 2026 a Octubre 2026",
                "20/11/2026",
                "22:05",
                "Gabriela Gómez",
            ],
            ["INF-00000002", "Automático", "Octubre 2026", "01/11/2026", "00:10", "Sistema"],
            ["INF-00000001", "Automático", "Septiembre 2026", "01/10/2026", "00:10", "Sistema"],
        ]
        cuerpo = contenido[contenido.index("<tbody") : contenido.index("</tbody>")]
        for informe in tres_informes:
            assert reverse("informes:ver_informe", args=[informe.pk]) in cuerpo
            assert reverse("informes:descargar_informe", args=[informe.pk]) not in cuerpo
        assert "Descargar" not in cuerpo
        assert respuesta.context["total_resultados"] == 3

    def test_el_paginado_y_sin_resultados(self, navegador):
        """[CP-2020]"""
        assert SIN_INFORMES in texto(pantalla(navegador))

        # Los 16 creados el 01/11/2026, uno por minuto, de las 00:01 a las 00:16.
        meses = [(anio, numero) for anio in (2025, 2026) for numero in range(1, 13)][:16]
        for orden, (anio, numero) in enumerate(meses, start=1):
            guardar_informe(
                orden, fecha_hora_creacion=en_hora(1, 11, 0, orden), **mes(numero, anio)
            )
        primera = pantalla(navegador)
        assert codigos(primera) == [f"INF-{n:08d}" for n in range(16, 1, -1)]
        assert primera.context["total_resultados"] == 16
        assert codigos(pantalla(navegador, page=2)) == ["INF-00000001"]

        # Pasar de página con el filtro: el enlace conserva la fecha.
        filtrada = texto(pantalla(navegador, fecha="2026-11-01"))
        enlace = re.search(r'<a\b[^>]*aria-label="Pagina siguiente"[^>]*href="([^"]*)"', filtrada)
        assert enlace is not None
        assert "fecha=2026-11-01" in enlace.group(1)
        siguiente = navegador.get(
            reverse("informes:informes") + enlace.group(1).replace("&amp;", "&")
        )
        assert codigos(siguiente) == ["INF-00000001"]

        respuesta = filtrar(navegador, q="INF-9")
        assert SIN_RESULTADOS in texto(respuesta)
        assert respuesta.context["total_resultados"] == 0


# ############################################################################
# 2. CONSULTAR Y DESCARGAR — D-1108 a D-1110
# ############################################################################


@pytest.mark.django_db
class TestConsultarYDescargar:
    def test_ver_un_informe(self, navegador, archivos_temporales):
        """[CP-2021]"""
        informe = con_pdf(guardar_informe(1), archivos_temporales)
        url_pdf = reverse("informes:pdf_informe", args=[informe.pk])
        url_descarga = reverse("informes:descargar_informe", args=[informe.pk])

        contenido = texto(ventana(navegador, informe))
        assert "Informe INF-00000001" in contenido
        assert re.search(rf'<(iframe|object|embed)\b[^>]*"{re.escape(url_pdf)}"', contenido)
        assert NO_MUESTRA in contenido
        assert re.search(rf'<a\b[^>]*href="{re.escape(url_descarga)}"[^>]*>', contenido)
        assert "Descargar" in contenido
        assert "Se descargó el informe INF-00000001." in contenido

        respuesta = navegador.get(url_pdf)
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"].startswith("inline")
        assert respuesta["X-Frame-Options"] == "SAMEORIGIN"
        assert b"".join(respuesta.streaming_content) == CONTENIDO_PDF

    def test_descargar_un_informe(self, navegador, archivos_temporales):
        """[CP-2022]"""
        informe = con_pdf(guardar_informe(1), archivos_temporales)

        respuesta = navegador.get(reverse("informes:descargar_informe", args=[informe.pk]))
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"] == 'attachment; filename="INF-00000001.pdf"'
        assert respuesta["X-Frame-Options"] == "DENY"
        assert b"".join(respuesta.streaming_content) == CONTENIDO_PDF

    def test_el_archivo_que_no_esta(self, navegador):
        """[CP-2023]"""
        informe = guardar_informe(1)
        aviso = "No se encontró el archivo del informe INF-00000001."

        contenido = texto(ventana(navegador, informe))
        assert aviso in contenido
        assert reverse("informes:pdf_informe", args=[informe.pk]) not in contenido
        assert reverse("informes:descargar_informe", args=[informe.pk]) not in contenido

        for nombre in ("informes:pdf_informe", "informes:descargar_informe"):
            respuesta = navegador.get(reverse(nombre, args=[informe.pk]))
            assert respuesta.status_code == 302
            assert respuesta.url == reverse("informes:informes")
            assert aviso in texto(navegador.get(respuesta.url))


# ############################################################################
# 3. FILTRAR Y BUSCAR — D-1111, D-1112
# ############################################################################


@pytest.mark.django_db
class TestFiltrarYBuscar:
    def test_filtrar_por_fecha(self, navegador, informes_por_fecha):
        """[CP-2024]"""
        respuesta = filtrar(navegador, fecha="2026-11-01")
        assert codigos(respuesta) == ["INF-00000003", "INF-00000002"]
        assert respuesta.context["total_resultados"] == 2
        # Con HTMX llega solo la tabla, con el contador, sin el menú lateral.
        assert menu(texto(respuesta)) == ""
        assert "2 informes" in limpio(texto(respuesta))

        respuesta = filtrar(navegador, fecha="")
        assert codigos(respuesta) == [
            "INF-00000004",
            "INF-00000003",
            "INF-00000002",
            "INF-00000001",
        ]
        assert respuesta.context["total_resultados"] == 4

    def test_buscar_por_codigo_con_la_fecha(self, navegador, informes_por_fecha):
        """[CP-2025]"""
        assert len(codigos(filtrar(navegador, q="inf-0000000"))) == 4
        assert codigos(filtrar(navegador, q="03")) == ["INF-00000003"]
        assert codigos(filtrar(navegador, q="0000000", fecha="2026-11-01")) == [
            "INF-00000003",
            "INF-00000002",
        ]
        assert SIN_RESULTADOS in texto(filtrar(navegador, q="04", fecha="2026-11-01"))

        contenido = texto(pantalla(navegador, q="03", fecha="2026-11-01"))
        assert re.search(r'<input\b[^>]*name="q"[^>]*value="03"', contenido)
        assert re.search(r'<input\b[^>]*name="fecha"[^>]*value="2026-11-01"', contenido)
        assert 'placeholder="Buscar informe"' in contenido
        assert "Limpiar filtros" in contenido


# ############################################################################
# 4. LOS RECORRIDOS COMPLETOS — D-1127
# ############################################################################


@pytest.fixture
def informe_generado(ventas, reservas, archivos_temporales):
    """INF-00000001, automático, de octubre de 2026, generado por el sistema con su PDF real."""
    with freeze_time(en_hora(1, 11, 0, 10)):
        informe = InformeVenta.generar(date(2026, 10, 1), date(2026, 10, 31))
    return informe, (archivos_temporales / informe.archivo.name).read_bytes()


@pytest.mark.django_db
class TestLosRecorridos:
    def test_recorrido_completo_de_cu_56(self, navegador, informe_generado):
        """[CP-2040]"""
        informe, contenido = informe_generado

        # Paso 1: la lista.
        lista = pantalla(navegador)
        assert ["INF-00000001", "Automático", "Octubre 2026"] == filas(texto(lista))[0][:3]
        assert "Sistema" in filas(texto(lista))[0]

        # Paso 2: "Ver" abre la ventana con el visor y "Descargar".
        url_pdf = reverse("informes:pdf_informe", args=[informe.pk])
        de_la_ventana = texto(ventana(navegador, informe))
        assert "Informe INF-00000001" in de_la_ventana
        visor = re.search(rf'<(iframe|object|embed)\b[^>]*"({re.escape(url_pdf)})"', de_la_ventana)
        assert visor is not None
        assert "Descargar" in de_la_ventana

        # Paso 3: el visor recibe el PDF del informe, para mostrarse en la página.
        respuesta = navegador.get(visor.group(2))
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"].startswith("inline")
        recibido = b"".join(respuesta.streaming_content)
        assert recibido == contenido
        assert recibido.startswith(b"%PDF")

    def test_recorrido_completo_de_cu_57(self, navegador, informe_generado):
        """[CP-2041]"""
        informe, contenido = informe_generado

        # Paso 1: la ventana, con "Descargar" y su aviso.
        assert "INF-00000001" in texto(pantalla(navegador))
        de_la_ventana = texto(ventana(navegador, informe))
        enlace = re.search(r'<a\b[^>]*href="([^"]+)"[^>]*>\s*Descargar\s*</a>', de_la_ventana)
        assert enlace is not None
        assert "Se descargó el informe INF-00000001." in de_la_ventana

        # Paso 2: "Descargar" baja el PDF del informe como archivo.
        respuesta = navegador.get(enlace.group(1))
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"] == 'attachment; filename="INF-00000001.pdf"'
        recibido = b"".join(respuesta.streaming_content)
        assert recibido == contenido
        assert recibido.startswith(b"%PDF")
