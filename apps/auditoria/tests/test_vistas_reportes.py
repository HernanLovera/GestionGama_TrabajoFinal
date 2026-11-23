"""
Pruebas de la pantalla de los reportes de auditoría (paso 7 de auditoría) —
Gestión Gama.

Pruebas de integración: piden la pestaña de reportes con el cliente de pruebas
de Django, como lo haría el navegador (los filtros y la ventana del reporte,
como los pide HTMX), y verifican lo que recibe el gerente. Los reportes se
guardan directamente en la base, con un PDF de prueba en una carpeta temporal.

Fuentes: CU-61, CU-62, CU-68, CU-69, RNF-02 y las decisiones del autor D-1214
a D-1222 (docs/Auditoria/pruebas/PRUEBAS_auditoria_pantalla_reportes.md), con
D-1188 a D-1190 y la pantalla de informes (D-1106 a D-1114).

Los nombres nuevos: las direcciones auditoria:reportes (la pestaña),
auditoria:ver_reporte (la ventana), auditoria:pdf_reporte (el PDF para
mostrar) y auditoria:descargar_reporte (la descarga); los parámetros q, fecha
y page; y los datos de la pantalla reportes y total_resultados.
"""

import re
from datetime import date

import pytest
from django.urls import reverse

from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import en_hora, guardar_reporte
from .test_vistas_logs import boton_auditoria, filas, limpio, menu, texto

SIN_ACCESO = "No tiene acceso a los reportes de auditoría."
SIN_REPORTES = "Todavía no hay reportes."
SIN_RESULTADOS = "No se encontraron reportes."
NO_MUESTRA = "Su navegador no puede mostrar el reporte aquí: use el botón Descargar."
CONTENIDO_PDF = b"%PDF-1.7 reporte de prueba"


# ---------------------------------------------------------------------------- ayudas


def pantalla(client, **parametros):
    return client.get(reverse("auditoria:reportes"), parametros)


def filtrar(client, **parametros):
    """Filtra o busca desde la pestaña, como lo hace HTMX."""
    return client.get(reverse("auditoria:reportes"), parametros, HTTP_HX_REQUEST="true")


def ventana(client, reporte):
    """La ventana del reporte, como la pide "Ver"."""
    return client.get(reverse("auditoria:ver_reporte", args=[reporte.pk]), HTTP_HX_REQUEST="true")


def codigos(respuesta):
    return [reporte.cod_reporte for reporte in respuesta.context["reportes"]]


def con_pdf(reporte, archivos):
    """Guarda en la carpeta temporal el PDF de prueba del reporte."""
    ruta = archivos / reporte.archivo.name
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(CONTENIDO_PDF)
    return reporte


def pestanas(contenido):
    """Las pestañas: su texto, su enlace y si es la activa."""
    return [
        (limpio(cuerpo), re.search(r'href="([^"]*)"', etiqueta).group(1), "activa" in clase)
        for etiqueta, clase, cuerpo in re.findall(
            r'(<a\b[^>]*class="(pestana[^"]*)"[^>]*>)(.*?)</a>', contenido, re.S
        )
        if re.search(r'href="([^"]*)"', etiqueta)
    ]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def navegador(client, gerente):
    """El navegador con la sesión de la gerente."""
    client.force_login(gerente)
    return client


@pytest.fixture
def martin(db):
    """El empleado Martín Sosa (martin@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
    )


@pytest.fixture
def tres_reportes(gerente, archivos_temporales):
    """Los reportes de la sección 1 del documento, con su PDF."""
    return [
        con_pdf(
            guardar_reporte(
                gerente,
                numero=1,
                fecha_hora_creacion=en_hora(16, 11, 8),
                periodo_desde=date(2026, 11, 1),
                periodo_hasta=date(2026, 11, 15),
            ),
            archivos_temporales,
        ),
        con_pdf(
            guardar_reporte(
                gerente,
                numero=2,
                fecha_hora_creacion=en_hora(23, 11, 9, 10),
                periodo_desde=date(2026, 11, 16),
                periodo_hasta=date(2026, 11, 22),
            ),
            archivos_temporales,
        ),
        con_pdf(
            guardar_reporte(
                gerente,
                numero=3,
                fecha_hora_creacion=en_hora(23, 11, 18, 30),
                periodo_desde=date(2026, 11, 23),
                periodo_hasta=date(2026, 11, 23),
            ),
            archivos_temporales,
        ),
    ]


@pytest.fixture
def reportes_por_fecha(gerente):
    """Los reportes de CP-2182, creados en los bordes del 23/11/2026."""
    return [
        guardar_reporte(gerente, numero=numero, fecha_hora_creacion=cuando)
        for numero, cuando in enumerate(
            (
                en_hora(22, 11, 23, 59),
                en_hora(23, 11, 0, 0),
                en_hora(23, 11, 23, 59),
                en_hora(24, 11, 0, 0),
            ),
            start=1,
        )
    ]


# ############################################################################
# 1. LA PESTAÑA — D-1214, D-1215, D-1221
# ############################################################################


@pytest.mark.django_db
class TestLaPestana:
    def test_quien_entra_a_los_reportes(self, client, gerente, martin, tres_reportes):
        """[CP-2176]"""
        reporte = tres_reportes[0]

        client.force_login(gerente)
        boton = boton_auditoria(texto(pantalla(client)))
        assert boton is not None
        assert "activo" in boton

        client.force_login(martin)
        for respuesta in (pantalla(client), filtrar(client, q="RPA")):
            assert "No tiene acceso" in texto(respuesta)
            assert "RPA-00000001" not in texto(respuesta)
        for respuesta in (
            ventana(client, reporte),
            client.get(reverse("auditoria:pdf_reporte", args=[reporte.pk])),
            client.get(reverse("auditoria:descargar_reporte", args=[reporte.pk])),
        ):
            assert SIN_ACCESO in texto(respuesta)
            assert "RPA-00000001" not in texto(respuesta)
            assert respuesta.get("Content-Type", "").startswith("text/html")

    def test_las_pestanas_y_la_lista(self, navegador, tres_reportes):
        """[CP-2177]"""
        respuesta = pantalla(navegador)
        contenido = texto(respuesta)

        assert re.search(r"<h1>\s*Auditoría\s*</h1>", contenido)
        assert "3 reportes" in limpio(contenido)
        assert pestanas(contenido) == [
            ("Logs", reverse("auditoria:logs"), False),
            ("Reportes", reverse("auditoria:reportes"), True),
        ]
        cabecera = limpio(contenido[contenido.index("<thead") : contenido.index("</thead>")])
        assert cabecera == (
            "Código Período Fecha de creación Hora de creación Generado por Acciones"
        )
        assert [fila[:5] for fila in filas(contenido)] == [
            ["RPA-00000003", "23/11/2026 al 23/11/2026", "23/11/2026", "18:30", "Gabriela Gómez"],
            ["RPA-00000002", "16/11/2026 al 22/11/2026", "23/11/2026", "09:10", "Gabriela Gómez"],
            ["RPA-00000001", "01/11/2026 al 15/11/2026", "16/11/2026", "08:00", "Gabriela Gómez"],
        ]
        cuerpo = contenido[contenido.index("<tbody") : contenido.index("</tbody>")]
        for reporte in tres_reportes:
            assert reverse("auditoria:ver_reporte", args=[reporte.pk]) in cuerpo
            assert reverse("auditoria:descargar_reporte", args=[reporte.pk]) not in cuerpo
        assert "Descargar" not in cuerpo
        assert respuesta.context["total_resultados"] == 3

        logs = texto(navegador.get(reverse("auditoria:logs")))
        assert ("Reportes", reverse("auditoria:reportes"), False) in pestanas(logs)

    def test_el_paginado_y_sin_resultados(self, navegador, gerente):
        """[CP-2178]"""
        vacia = pantalla(navegador)
        assert SIN_REPORTES in texto(vacia)
        assert "0 reportes" in limpio(texto(vacia))

        for numero in range(1, 17):
            guardar_reporte(
                gerente,
                numero=numero,
                fecha_hora_creacion=en_hora(23, 11, 0, numero),
                periodo_desde=date(2026, 11, 22),
                periodo_hasta=date(2026, 11, 22),
            )
        primera = pantalla(navegador)
        assert codigos(primera) == [f"RPA-{n:08d}" for n in range(16, 1, -1)]
        assert primera.context["total_resultados"] == 16
        assert codigos(pantalla(navegador, page=2)) == ["RPA-00000001"]

        filtrada = texto(pantalla(navegador, fecha="2026-11-23"))
        enlace = re.search(r'<a\b[^>]*aria-label="Pagina siguiente"[^>]*href="([^"]*)"', filtrada)
        assert enlace is not None
        assert "fecha=2026-11-23" in enlace.group(1)
        siguiente = navegador.get(
            reverse("auditoria:reportes") + enlace.group(1).replace("&amp;", "&")
        )
        assert codigos(siguiente) == ["RPA-00000001"]

        respuesta = filtrar(navegador, q="RPA-9")
        assert SIN_RESULTADOS in texto(respuesta)
        assert respuesta.context["total_resultados"] == 0


# ############################################################################
# 2. CONSULTAR Y DESCARGAR — D-1216 a D-1218
# ############################################################################


@pytest.mark.django_db
class TestConsultarYDescargar:
    def test_ver_un_reporte(self, navegador, tres_reportes):
        """[CP-2179]"""
        reporte = tres_reportes[1]
        url_pdf = reverse("auditoria:pdf_reporte", args=[reporte.pk])
        url_descarga = reverse("auditoria:descargar_reporte", args=[reporte.pk])

        contenido = texto(ventana(navegador, reporte))
        assert "Reporte RPA-00000002" in contenido
        assert re.search(rf'<(iframe|object|embed)\b[^>]*"{re.escape(url_pdf)}"', contenido)
        assert NO_MUESTRA in contenido
        assert re.search(rf'<a\b[^>]*href="{re.escape(url_descarga)}"[^>]*>', contenido)
        assert "Descargar" in contenido
        assert "Se descargó el reporte RPA-00000002." in contenido

        respuesta = navegador.get(url_pdf)
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"].startswith("inline")
        assert respuesta["X-Frame-Options"] == "SAMEORIGIN"
        assert b"".join(respuesta.streaming_content) == CONTENIDO_PDF

    def test_descargar_un_reporte(self, navegador, tres_reportes):
        """[CP-2180]"""
        reporte = tres_reportes[1]

        respuesta = navegador.get(reverse("auditoria:descargar_reporte", args=[reporte.pk]))
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"] == 'attachment; filename="RPA-00000002.pdf"'
        assert respuesta["X-Frame-Options"] == "DENY"
        assert b"".join(respuesta.streaming_content) == CONTENIDO_PDF

    def test_el_archivo_que_no_esta(self, navegador, gerente):
        """[CP-2181]"""
        reporte = guardar_reporte(gerente, numero=1)
        aviso = "No se encontró el archivo del reporte RPA-00000001."

        contenido = texto(ventana(navegador, reporte))
        assert aviso in contenido
        assert reverse("auditoria:pdf_reporte", args=[reporte.pk]) not in contenido
        assert reverse("auditoria:descargar_reporte", args=[reporte.pk]) not in contenido

        for nombre in ("auditoria:pdf_reporte", "auditoria:descargar_reporte"):
            respuesta = navegador.get(reverse(nombre, args=[reporte.pk]))
            assert respuesta.status_code == 302
            assert respuesta.url == reverse("auditoria:reportes")
            assert aviso in texto(navegador.get(respuesta.url))

        inexistente = navegador.get(
            reverse("auditoria:ver_reporte", args=[999]), HTTP_HX_REQUEST="true"
        )
        assert "El reporte no existe." in texto(inexistente)


# ############################################################################
# 3. FILTRAR Y BUSCAR — D-1219, D-1220
# ############################################################################


@pytest.mark.django_db
class TestFiltrarYBuscar:
    def test_filtrar_por_fecha(self, navegador, reportes_por_fecha):
        """[CP-2182]"""
        respuesta = filtrar(navegador, fecha="2026-11-23")
        assert codigos(respuesta) == ["RPA-00000003", "RPA-00000002"]
        assert respuesta.context["total_resultados"] == 2
        assert menu(texto(respuesta)) == ""
        assert "2 reportes" in limpio(texto(respuesta))

        respuesta = filtrar(navegador, fecha="")
        assert codigos(respuesta) == [
            "RPA-00000004",
            "RPA-00000003",
            "RPA-00000002",
            "RPA-00000001",
        ]

    def test_buscar_por_codigo_con_la_fecha(self, navegador, reportes_por_fecha):
        """[CP-2183]"""
        assert len(codigos(filtrar(navegador, q="rpa-0000000"))) == 4
        assert codigos(filtrar(navegador, q="03")) == ["RPA-00000003"]
        assert codigos(filtrar(navegador, q="0000000", fecha="2026-11-23")) == [
            "RPA-00000003",
            "RPA-00000002",
        ]
        assert SIN_RESULTADOS in texto(filtrar(navegador, q="04", fecha="2026-11-23"))

        contenido = texto(pantalla(navegador, q="03", fecha="2026-11-23"))
        assert re.search(r'<input\b[^>]*name="q"[^>]*value="03"', contenido)
        assert re.search(r'<input\b[^>]*name="fecha"[^>]*value="2026-11-23"', contenido)
        assert 'placeholder="Buscar reporte"' in contenido
        assert "Limpiar filtros" in contenido
        assert re.search(r'hx-trigger="[^"]*delay:400ms[^"]*"', contenido)


# ############################################################################
# 4. EL RECORRIDO COMPLETO — D-1237
# ############################################################################


@pytest.mark.django_db
class TestElRecorrido:
    def test_recorrido_completo_de_cu_62(self, client, gerente, archivos_temporales):
        """[CP-2199]"""
        from django.utils import timezone

        from apps.auditoria.models import ReporteAuditoria

        # Antes: un reporte generado por el sistema, con su PDF real.
        hoy = timezone.localdate()
        reporte = ReporteAuditoria.generar(hoy, hoy, gerente)
        guardado = (archivos_temporales / reporte.archivo.name).read_bytes()
        client.force_login(gerente)

        # Paso 1: la pestaña de reportes, con el reporte y su "Ver".
        lista = texto(pantalla(client))
        assert "RPA-00000001" in lista
        ver = re.search(r'hx-get="([^"]+)"[^>]*>(?:(?!</button>).)*Ver', lista, re.S)
        assert ver is not None

        # Paso 2: la ventana, con "Descargar" y su aviso.
        de_la_ventana = texto(client.get(ver.group(1), HTTP_HX_REQUEST="true"))
        assert "Reporte RPA-00000001" in de_la_ventana
        descargar = re.search(r'<a\b[^>]*href="([^"]+)"[^>]*>\s*Descargar\s*</a>', de_la_ventana)
        assert descargar is not None
        assert "Se descargó el reporte RPA-00000001." in de_la_ventana

        # Paso 3: "Descargar" baja el PDF del reporte como archivo.
        respuesta = client.get(descargar.group(1))
        assert respuesta["Content-Type"] == "application/pdf"
        assert respuesta["Content-Disposition"] == 'attachment; filename="RPA-00000001.pdf"'
        recibido = b"".join(respuesta.streaming_content)
        assert recibido == guardado
        assert recibido.startswith(b"%PDF")
