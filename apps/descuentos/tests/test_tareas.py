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
        (lote.cant_unidades, (lote.fecha_expiracion - HOY).days)
        for lote in descuento.producto.lotes.all()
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

    def test_al_vencer_un_lote_anuncia_el_fin_del_descuento(
        self, desc_expiracion, paquete_expirable, anuncios
    ):
        """[CP-521]"""
        # 10 días de anticipación: el lote de 3 días lo hace Activo.
        paquete_expirable.cargar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)

        revisar_descuentos(fecha=en(4))  # el lote de 3 días venció ayer

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.INACTIVO
        # Los lotes los quita la tarea de inventario (D-719).
        assert guardados(desc_expiracion) == [(Decimal("10"), 3), (Decimal("20"), 60)]
        assert stock(paquete_expirable) == Decimal("30")
        assert anuncios == [anuncio("Fin de descuento por expiración", "Vencimiento latex")]

    def test_un_lote_que_entra_en_la_anticipacion(self, desc_expiracion, anuncios):
        """[CP-522]"""
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(15))], fecha=HOY)  # Inactivo

        revisar_descuentos(fecha=en(5))  # faltan 10 días: entra en la anticipación

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.ACTIVO
        assert anuncios == [anuncio("Inicio de descuento por expiración", "Vencimiento latex")]

    def test_sin_cambios_no_se_anuncia_nada(self, desc_expiracion, paquete_expirable, anuncios):
        """[CP-523]"""
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        revisar_descuentos(fecha=en(1))

        assert guardados(desc_expiracion) == [(Decimal("30"), 60)]
        assert stock(paquete_expirable) == Decimal("30")
        assert anuncios == []

    def test_los_dados_de_baja_no_se_procesan(self, desc_expiracion, paquete_expirable, anuncios):
        """[CP-524]"""
        paquete_expirable.cargar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        desc_expiracion.dar_baja()
        desc_expiracion.refresh_from_db()
        estado = desc_expiracion.estado_desc

        revisar_descuentos(fecha=en(4))

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == estado
        assert guardados(desc_expiracion) == [(Decimal("10"), 3), (Decimal("20"), 60)]
        assert stock(paquete_expirable) == Decimal("30")
        assert anuncios == []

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
        paquete_expirable.cargar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        cemento = DescPorExpiracion.crear("Vto cemento", 30, 10, paquete_expirable_por_peso)
        paquete_expirable_por_peso.cargar_lotes(
            [(Decimal("2"), en(3)), (Decimal("10"), en(60))], fecha=HOY
        )
        for descuento in (desc_expiracion, cemento):
            descuento.refresh_from_db()
            assert descuento.estado_desc == Descuento.EstadoDescuento.ACTIVO
        original = DescPorExpiracion.actualizar_estado

        def actualizar(descuento, fecha=None):
            if descuento.pk == desc_expiracion.pk:
                raise DatabaseError("conexión perdida")
            return original(descuento, fecha)

        with patch.object(DescPorExpiracion, "actualizar_estado", actualizar):
            revisar_descuentos(fecha=en(4))

        desc_expiracion.refresh_from_db()
        cemento.refresh_from_db()
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.ACTIVO
        assert cemento.estado_desc == Descuento.EstadoDescuento.INACTIVO
        assert anuncio("Fin de descuento por expiración", "Vencimiento latex") not in anuncios
        assert anuncio("Fin de descuento por expiración", "Vto cemento") in anuncios


# ############################################################################
# 32. CAJA BLANCA: LA FALLA AL REVISAR LAS RESERVAS — D-914
# ############################################################################


class TestCajaBlancaTarea:
    def test_una_falla_al_revisar_las_reservas_se_registra(self, desc_expiracion, caplog):
        """[CP-1639]"""
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(15))], fecha=HOY)  # Inactivo

        with (
            patch(
                "apps.descuentos.tasks.cancelar_reservas_obsoletas",
                side_effect=DatabaseError("conexión perdida"),
            ),
            caplog.at_level("ERROR"),
        ):
            revisar_descuentos(fecha=en(5))  # faltan 10 días: entra en la anticipación

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.ACTIVO
        assert "No se pudieron revisar las reservas." in caplog.text
