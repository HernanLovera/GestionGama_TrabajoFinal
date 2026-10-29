"""
Pruebas de la tarea diaria del módulo de Descuentos — Gestión Gama.

Pruebas de integración: ejecutan la tarea sobre la base de prueba, con la fecha
como dato, y verifican lo que queda registrado y lo que se anuncia para las
notificaciones.

Fuentes: RNF-04, RNF-05, RNF-10 y las decisiones del autor D-155, D-162, D-235,
D-269 y D-275 a D-278.

La tarea corre todos los días a las 00:00 (D-276). Celery la llama sin datos; las
pruebas le pasan la fecha, como hace el modelo con las operaciones que dependen
del día.

Puntos de contacto simulados (D-43: solo en las fronteras):
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - proveedores (DEP-05): iniciar_reposicion_automatica, donde lo usa el modelo
    de inventario cuando el stock queda bajo el umbral;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.db import DatabaseError

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, Descuento
from apps.descuentos.tasks import revisar_descuentos
from apps.inventario.models import ProductoEmpaquetado

from .conftest import HOY
from .test_models import en

REPOSICION = "apps.inventario.models.iniciar_reposicion_automatica"  # DEP-05


def guardados(descuento):
    """Los lotes guardados del descuento, como (cantidad, días desde HOY)."""
    return [
        (lote.cant_unidades, (lote.fecha_expiracion - HOY).days) for lote in descuento.lotes.all()
    ]


def stock(producto):
    return ProductoEmpaquetado.objects.get(pk=producto.pk).cant_stock


def anuncio(operacion, detalle, exito=True, error=None):
    """Un anuncio de la tarea: sin usuario, porque lo hace el sistema (D-277)."""
    return {
        "usuario": None,
        "operacion": operacion,
        "detalle": detalle,
        "exito": exito,
        "error": error,
    }


@pytest.fixture
def anuncios():
    """Oyente de prueba en lugar del módulo de notificaciones (RNF-10, D-79)."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


# ############################################################################
# 20. TAREA DIARIA — RNF-04, RNF-05, D-162, D-269, D-275 a D-278
# ############################################################################


class TestTareaDiaria:
    def test_esta_programada_a_las_cero_horas(self):
        """[CP-520]"""
        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.descuentos.tasks.revisar_descuentos"
        ]

        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(hour=0, minute=0)

    def test_quita_los_lotes_vencidos_y_lo_anuncia(
        self, desc_expiracion, paquete_expirable, anuncios
    ):
        """[CP-521]"""
        # 10 días de anticipación: el lote de 3 días lo hace Activo.
        desc_expiracion.asociar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)

        revisar_descuentos(fecha=en(4))  # el lote de 3 días venció ayer

        assert guardados(desc_expiracion) == [(Decimal("20"), 60)]
        assert stock(paquete_expirable) == Decimal("20")
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.INACTIVO
        assert anuncios == [
            anuncio(
                "Vencimiento de lotes",
                '"Vencimiento latex": 10 unidades vencidas de "Latex interior 4 L"',
            ),
            anuncio("Fin de descuento por expiración", "Vencimiento latex"),
        ]

    def test_un_lote_que_entra_en_la_anticipacion(self, desc_expiracion, anuncios):
        """[CP-522]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(15))], fecha=HOY)  # Inactivo

        revisar_descuentos(fecha=en(5))  # faltan 10 días: entra en la anticipación

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.ACTIVO
        assert anuncios == [anuncio("Inicio de descuento por expiración", "Vencimiento latex")]

    def test_sin_cambios_no_se_anuncia_nada(self, desc_expiracion, paquete_expirable, anuncios):
        """[CP-523]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        revisar_descuentos(fecha=en(1))

        assert guardados(desc_expiracion) == [(Decimal("30"), 60)]
        assert stock(paquete_expirable) == Decimal("30")
        assert anuncios == []

    def test_los_dados_de_baja_no_se_procesan(self, desc_expiracion, paquete_expirable, anuncios):
        """[CP-524]"""
        desc_expiracion.asociar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        desc_expiracion.dar_baja()

        revisar_descuentos(fecha=en(4))

        assert guardados(desc_expiracion) == [(Decimal("10"), 3), (Decimal("20"), 60)]
        assert stock(paquete_expirable) == Decimal("30")
        assert anuncios == []

    def test_bajo_el_umbral_se_inicia_la_reposicion(
        self, desc_expiracion, paquete_expirable, django_capture_on_commit_callbacks
    ):
        """[CP-525]"""
        # LAT004 tiene umbral 10: al vencer 25 unidades, quedan 5.
        desc_expiracion.asociar_lotes([(Decimal("25"), en(3)), (Decimal("5"), en(60))], fecha=HOY)

        with patch(REPOSICION) as reposicion, django_capture_on_commit_callbacks(execute=True):
            revisar_descuentos(fecha=en(4))

        assert stock(paquete_expirable) == Decimal("5")
        reposicion.assert_called_once()
        assert reposicion.call_args.args[0].pk == paquete_expirable.pk

    @pytest.mark.parametrize(
        "fecha, situacion, esperado",
        [
            (date(2027, 1, 1), "activo", [("Inicio de descuento por plazo", "Verano")]),
            (date(2027, 4, 1), "activo", [("Fin de descuento por plazo", "Verano")]),
            (date(2027, 2, 10), "activo", []),
            (date(2027, 1, 1), "desactivado", []),
            (date(2027, 1, 1), "dado_de_baja", []),
        ],
        ids=["empieza", "termina", "en_curso", "desactivado", "dado_de_baja"],
    )
    def test_descuentos_por_plazo_que_entran_o_salen_de_vigencia(
        self, desc_plazo, anuncios, fecha, situacion, esperado
    ):
        """[CP-526]"""
        # "Verano": del 01/01 al 31/03.
        if situacion == "desactivado":
            desc_plazo.desactivar()
        elif situacion == "dado_de_baja":
            desc_plazo.dar_baja()

        revisar_descuentos(fecha=fecha)

        assert anuncios == [anuncio(operacion, detalle) for operacion, detalle in esperado]

    def test_una_falla_no_frena_a_los_demas(
        self, desc_expiracion, paquete_expirable, paquete_expirable_por_peso, anuncios
    ):
        """[CP-527]"""
        desc_expiracion.asociar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        cemento = DescPorExpiracion.crear("Vto cemento", 30, 5, paquete_expirable_por_peso)
        cemento.asociar_lotes([(Decimal("2"), en(3)), (Decimal("10"), en(60))], fecha=HOY)
        original = DescPorExpiracion.quitar_lotes_vencidos

        def quitar(descuento, fecha=None):
            if descuento.pk == desc_expiracion.pk:
                raise DatabaseError("conexión perdida")
            return original(descuento, fecha)

        with patch.object(DescPorExpiracion, "quitar_lotes_vencidos", quitar):
            revisar_descuentos(fecha=en(4))

        # El de LAT004 falla y queda como estaba; el de CEM001 se procesa igual.
        assert guardados(desc_expiracion) == [(Decimal("10"), 3), (Decimal("20"), 60)]
        assert stock(paquete_expirable) == Decimal("30")
        assert guardados(cemento) == [(Decimal("10"), 60)]
        assert (
            anuncio(
                "Vencimiento de lotes", "Vencimiento latex", exito=False, error="conexión perdida"
            )
            in anuncios
        )
        assert (
            anuncio(
                "Vencimiento de lotes",
                '"Vto cemento": 2 unidades vencidas de "Bolsa de cemento 25 kg"',
            )
            in anuncios
        )
