"""
Pruebas del informe mensual automático (paso 5 de informes) — Gestión Gama.

Pruebas de integración de la tarea generar_informe_mensual con los modelos de
informes, ventas y usuarios: la llaman con una fecha fija (como Celery la
llamaría ese día), con ventas guardadas directamente en la base y los archivos
en una carpeta temporal. Los correos quedan guardados en memoria; los avisos,
en un oyente de prueba del anuncio de operaciones. Las fallas del correo y de
la generación se simulan.

Fuentes: CU-54 y las decisiones del autor D-1100 a D-1105
(docs/Informes/pruebas/PRUEBAS_informes_automatico.md), con D-1086.
"""

import re
from datetime import date
from unittest.mock import patch

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.core import mail
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.informes.models import InformeVenta
from apps.informes.tasks import generar_informe_mensual

from .test_calculo import alta, categoria, con_renglones, en, vender  # noqa: F401

GENERADO = "Informe mensual generado"
SIN_ENVIAR = "Informe mensual sin enviar"
NO_GENERADO = "Informe mensual no generado"
OCTUBRE = (date(2026, 10, 1), date(2026, 10, 31))


def correr(dia, mes, anio=2026, hora=0, minuto=10):
    """Ejecuta la tarea ese día, a esa hora (como la llamaría Celery)."""
    with freeze_time(en(dia, mes, hora, minuto, anio)):
        generar_informe_mensual(date(anio, mes, dia))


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
def usuarios(gerente, cajero):
    """La gerente (hay una sola, siempre activa) y el empleado cajero1."""
    return gerente


@pytest.fixture
def ventas_de_ejemplo(usuarios, vender, alta):  # noqa: F811
    """Las ventas de septiembre y octubre de CP-2011."""
    taladro = alta("Taladro percutor 650 W", "HER0190", categoria("Herramientas"))
    con_renglones(vender, 1, en(15, 9), [(taladro, "1", "1000.00")], ganancia="200.00")
    con_renglones(vender, 2, en(10, 10), [(taladro, "2", "1500.00")], ganancia="900.00")
    return usuarios


def automaticos():
    return InformeVenta.objects.filter(es_automatico=True).order_by("cod_informe")


def avisos(anuncios, operacion):
    return [a for a in anuncios if a["operacion"] == operacion]


def del_sistema_para_el_gerente(aviso):
    return aviso["usuario"] is None and aviso.get("solo_gerente") is True


# ############################################################################
# 1. LA TAREA — D-1100 a D-1102
# ############################################################################


@pytest.mark.django_db
class TestLaTarea:
    def test_el_informe_del_mes_pasado_el_dia_1(
        self, ventas_de_ejemplo, anuncios, archivos_temporales
    ):
        """[CP-2011]"""
        correr(1, 11)

        [informe] = InformeVenta.objects.all()
        assert (
            informe.cod_informe,
            informe.es_automatico,
            informe.usuario,
            informe.fecha_hora_creacion,
            informe.periodo_desde,
            informe.periodo_hasta,
        ) == ("INF-00000001", True, None, en(1, 11, 0, 10), *OCTUBRE)
        assert [v.venta.cod_venta for v in informe.ventas.all()] == ["VTA-00000002"]
        contenido = (archivos_temporales / informe.archivo.name).read_bytes()

        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Informe mensual de ventas — Octubre 2026"
        assert correo.body == (
            "Se generó el informe mensual de ventas INF-00000001, del 01/10/2026 al "
            "31/10/2026. Lo encontrás adjunto y en la pantalla de informes.\n\n-Gama"
        )
        [(nombre, adjunto, tipo)] = correo.attachments
        assert (nombre, tipo) == ("INF-00000001.pdf", "application/pdf")
        assert adjunto == contenido

        [aviso] = avisos(anuncios, GENERADO)
        assert aviso["detalle"] == "INF-00000001 (octubre 2026)"
        assert del_sistema_para_el_gerente(aviso)

    def test_un_solo_automatico_por_mes(self, ventas_de_ejemplo, archivos_temporales):
        """[CP-2012]"""
        with freeze_time(en(31, 10, 18, 0)):
            InformeVenta.generar(date(2026, 9, 1), date(2026, 10, 31), ventas_de_ejemplo)

        correr(1, 11)
        assert [(i.cod_informe, i.periodo_desde) for i in automaticos()] == [
            ("INF-00000002", date(2026, 10, 1))
        ]
        assert len(mail.outbox) == 1

        correr(1, 11, minuto=15)
        correr(2, 11)
        correr(15, 11)
        assert automaticos().count() == 1
        assert len(mail.outbox) == 1

        correr(1, 12)
        assert [(i.cod_informe, i.periodo_desde, i.periodo_hasta) for i in automaticos()] == [
            ("INF-00000002", *OCTUBRE),
            ("INF-00000003", date(2026, 11, 1), date(2026, 11, 30)),
        ]

    def test_el_servidor_apagado_el_dia_1(self, ventas_de_ejemplo, archivos_temporales):
        """[CP-2013]"""
        correr(5, 12)

        assert [(i.cod_informe, i.periodo_desde, i.periodo_hasta) for i in automaticos()] == [
            ("INF-00000001", date(2026, 11, 1), date(2026, 11, 30))
        ]
        assert InformeVenta.objects.count() == 1

    def test_un_mes_sin_operaciones(self, gerente, anuncios, archivos_temporales):
        """[CP-2014]"""
        correr(1, 11)

        [informe] = automaticos()
        assert (informe.periodo_desde, informe.periodo_hasta) == OCTUBRE
        assert (informe.ventas.count(), informe.reservas.count()) == (0, 0)
        [correo] = mail.outbox
        assert correo.attachments[0][0] == "INF-00000001.pdf"
        assert len(avisos(anuncios, GENERADO)) == 1


# ############################################################################
# 2. LAS FALLAS — D-1102, D-1103
# ############################################################################


@pytest.mark.django_db
class TestLasFallas:
    def test_si_falla_el_correo(self, ventas_de_ejemplo, anuncios, archivos_temporales):
        """[CP-2015]"""
        with patch("django.core.mail.EmailMessage.send", side_effect=ConnectionError("sin red")):
            correr(1, 11)

        [informe] = InformeVenta.objects.all()
        assert (archivos_temporales / informe.archivo.name).exists()
        assert mail.outbox == []
        [aviso] = avisos(anuncios, SIN_ENVIAR)
        assert aviso["detalle"] == (
            "El informe INF-00000001 (octubre 2026) se guardó, pero no se pudo enviar por "
            "correo: consúltelo desde la pantalla de informes."
        )
        assert del_sistema_para_el_gerente(aviso)
        assert avisos(anuncios, GENERADO) == []

        correr(2, 11)
        assert InformeVenta.objects.count() == 1
        assert mail.outbox == []

    def test_si_falla_la_generacion(self, ventas_de_ejemplo, anuncios, archivos_temporales):
        """[CP-2016]"""
        with patch("weasyprint.HTML.write_pdf", side_effect=RuntimeError("falla el PDF")):
            correr(1, 11)

        assert InformeVenta.objects.count() == 0
        carpeta = archivos_temporales / "informes"
        assert not carpeta.exists() or not any(carpeta.iterdir())
        assert mail.outbox == []
        [aviso] = avisos(anuncios, NO_GENERADO)
        assert aviso["detalle"] == (
            "No se pudo generar el informe de octubre 2026: se intentará de nuevo la noche "
            "siguiente."
        )
        assert del_sistema_para_el_gerente(aviso)

        correr(2, 11)
        [informe] = automaticos()
        assert (informe.cod_informe, informe.periodo_desde) == ("INF-00000001", date(2026, 10, 1))
        assert len(mail.outbox) == 1
        assert len(avisos(anuncios, GENERADO)) == 1


# ############################################################################
# 3. LA PROGRAMACIÓN — D-1104
# ############################################################################


class TestLaProgramacion:
    def test_la_tarea_programada(self):
        """[CP-2017]"""
        tarea = settings.CELERY_BEAT_SCHEDULE["generar-informe-mensual"]
        assert tarea["task"] == "apps.informes.tasks.generar_informe_mensual"
        assert tarea["schedule"] == crontab(hour=0, minute=10)
        assert generar_informe_mensual.name == "apps.informes.tasks.generar_informe_mensual"


# ############################################################################
# 4. EL RECORRIDO COMPLETO — D-1127
# ############################################################################


@pytest.mark.django_db
class TestElRecorrido:
    def test_recorrido_completo_de_cu_54(
        self, client, gerente, ventas, reservas, anuncios, archivos_temporales
    ):
        """[CP-2038]"""
        # Paso 1: el 01/11/2026 a las 00:10 corre la tarea.
        correr(1, 11)

        [informe] = InformeVenta.objects.all()
        assert (informe.cod_informe, informe.es_automatico, informe.usuario) == (
            "INF-00000001",
            True,
            None,
        )
        assert (informe.periodo_desde, informe.periodo_hasta) == OCTUBRE
        assert (informe.ventas.count(), informe.reservas.count()) == (2, 2)
        contenido = (archivos_temporales / informe.archivo.name).read_bytes()
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Informe mensual de ventas — Octubre 2026"
        [(nombre, adjunto, tipo)] = correo.attachments
        assert (nombre, adjunto, tipo) == ("INF-00000001.pdf", contenido, "application/pdf")
        assert len(avisos(anuncios, GENERADO)) == 1

        # Paso 2: la gerente abre la pantalla de informes.
        with freeze_time(en(1, 11, 9, 0)):
            client.force_login(gerente)
            pantalla = client.get(reverse("informes:informes")).content.decode()
        texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", pantalla))
        assert "INF-00000001 Automático Octubre 2026 01/11/2026 00:10 Sistema" in texto
