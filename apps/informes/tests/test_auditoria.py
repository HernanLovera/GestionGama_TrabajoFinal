"""
Pruebas de los logs de auditoría de informes (paso 2f de auditoría) — Gestión Gama.

Cada informe se genera con su tarea (el mensual, la de cada noche; el de la
gerente, la del pedido), como en las pruebas de informes, y se verifica su log:
el tipo, la operación, el módulo, el usuario y la instancia posterior. El
reloj, fijo; los correos, los de prueba de Django.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1177 a D-1181
(docs/Auditoria/pruebas/PRUEBAS_auditoria_informes.md), con D-1136 a D-1144.
"""

from datetime import date

import pytest
from django.core import mail
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.informes.models import InformeVenta
from apps.informes.tasks import generar_informe_a_pedido, generar_informe_mensual

pytestmark = pytest.mark.django_db

INFORME = {
    "cod_informe": "INF-00000001",
    "periodo_desde": "2026-10-01",
    "periodo_hasta": "2026-10-31",
    "archivo": "informes/INF-00000001.pdf",
}


# ---------------------------------------------------------------------------- ayudas


def el_log(operacion):
    """El único log de la operación."""
    [log] = LogAuditoria.objects.filter(operacion=operacion)
    return log


def de(log, quien):
    """El log es un alta del módulo de informes, de quien la hizo (o del sistema)."""
    nombre = "Sistema" if quien is None else f"{quien.nombre_usuario} {quien.apellido_usuario}"
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        "Alta",
        "Informes",
        quien,
        nombre,
    )


def mensual():
    """La tarea de cada noche, el 01/11/2026 a las 00:10: el informe de octubre."""
    with freeze_time("2026-11-01 00:10:00-03:00"):
        generar_informe_mensual(date(2026, 11, 1))


def a_pedido(gerente):
    """La tarea del informe de octubre de 2026 que pidió la gerente."""
    with freeze_time("2026-11-22 10:00:00-03:00"):
        generar_informe_a_pedido("2026-10-01", "2026-10-31", gerente.pk)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


# ############################################################################
# 1. LOS INFORMES — D-1177, D-1178
# ############################################################################


class TestLosInformes:
    def test_el_informe_mensual(self, gerente, ventas):
        """[CP-2135]"""
        mensual()

        log = el_log("Informe mensual generado")
        assert de(log, None)
        assert log.instancia_anterior is None
        informe = log.instancia_posterior["informe"]
        assert {clave: informe[clave] for clave in INFORME} == INFORME
        assert (informe["es_automatico"], informe["usuario"]) == (True, None)
        assert informe["fecha_hora_creacion"] == "2026-11-01T00:10:00-03:00"
        # Sin las ventas ni su cantidad.
        assert set(log.instancia_posterior) == {"informe"}
        assert "VTA-00000001" not in str(log.instancia_posterior)

    def test_el_informe_a_pedido(self, gerente, ventas):
        """[CP-2136]"""
        a_pedido(gerente)

        log = el_log("Informe de ventas generado")
        assert de(log, gerente)
        assert log.instancia_anterior is None
        informe = log.instancia_posterior["informe"]
        assert {clave: informe[clave] for clave in INFORME} == INFORME
        assert (informe["es_automatico"], informe["usuario"]) == (False, "Gabriela Gómez")

    def test_si_falla_el_log_de_un_informe(
        self, gerente, ventas, anuncios, monkeypatch, archivos_temporales
    ):
        """[CP-2137]"""

        def falla(self, *args, **kwargs):
            raise RuntimeError("no se pudo guardar el log")

        monkeypatch.setattr(LogAuditoria, "save", falla)
        carpeta = archivos_temporales / "informes"

        # Paso 1: el mensual.
        mensual()
        assert not InformeVenta.objects.exists()
        assert not carpeta.exists() or not any(carpeta.iterdir())
        assert [a["operacion"] for a in anuncios] == ["Informe mensual no generado"]

        # Paso 2: el de la gerente.
        a_pedido(gerente)
        assert not InformeVenta.objects.exists()
        assert not carpeta.exists() or not any(carpeta.iterdir())
        assert [a["operacion"] for a in anuncios][1:] == ["Informe de ventas no generado"]
        [correo] = mail.outbox
        assert correo.subject.startswith("Informe de ventas no generado")
        assert not LogAuditoria.objects.exists()
