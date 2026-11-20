"""
Pruebas de la tarea diaria de los lotes — Gestión Gama.

Pruebas de integración: ejecutan la tarea sobre la base de prueba, con la fecha
como dato, y verifican lo que queda registrado y lo que se anuncia para las
notificaciones.

Fuentes: RNF-05, RNF-10 y las decisiones del autor D-162, D-235, D-278, D-713 y
D-719 (docs/Inventario/pruebas/PRUEBAS_inventario_modelos.md, sección 26).

La tarea corre todos los días a las 00:05, después de la de descuentos (D-719).
Celery la llama sin datos; las pruebas le pasan la fecha.

Puntos de contacto simulados (D-43: solo en las fronteras):
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - (la reposición automática, DEP-05, es la real: D-1043);
  - base de datos: para simular una falla inesperada, se lanza DatabaseError.
"""

from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.db import DatabaseError

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Lote,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    Tamano,
)
from apps.inventario.tasks import revisar_lotes

pytestmark = pytest.mark.django_db

HOY = date(2026, 10, 18)


def en(dias):
    return HOY + timedelta(days=dias)


def lotes_de(producto):
    """Los lotes del producto, como (cantidad, días desde HOY)."""
    return [
        (lote.cant_unidades, (lote.fecha_expiracion - HOY).days)
        for lote in Lote.objects.filter(producto_id=producto.pk).order_by("fecha_expiracion")
    ]


def stock(producto):
    return Producto.objects.get(pk=producto.pk).cant_stock


def anuncio(operacion, detalle, exito=True, error=None):
    """Un anuncio de la tarea: sin usuario, porque lo hace el sistema."""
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


@pytest.fixture
def datos_paquete(db):
    FormulaCalculo.obtener_formula()
    return {
        "nombre": "Latex interior 4 L",
        "cod_producto": "LAT004",
        "marca": Marca.objects.create(nombre="Alba"),
        "modelo": Modelo.objects.create(nombre="Interior"),
        "categoria": Categoria.objects.create(nombre="Pinturas"),
        "tamano": Tamano.objects.create(nombre="4 L"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": True,
        "cant_paquete": Decimal("1"),
        "cant_reposicion": 20,
        "cant_stock": Decimal("30"),
        "umbral_minimo": 10,
    }


@pytest.fixture
def latex(datos_paquete):
    """LAT004 "Latex interior 4 L", expirable, stock 30, umbral 10."""
    return ProductoEmpaquetado.crear(**datos_paquete)


@pytest.fixture
def cemento(datos_paquete):
    """CEM001 "Bolsa de cemento 25 kg", expirable, stock 12 bolsas, sin descuento."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            cant_stock=Decimal("12"),
            umbral_minimo=5,
        )
    )


@pytest.fixture
def con_vencidos(latex, cemento):
    """
    LAT004 con lotes de 10 (vence en 3 días) y 20 (en 60) y su descuento
    "Vencimiento latex" (10 días); CEM001, sin descuento, con lotes de 2 bolsas
    (vence en 3 días) y de 10 (en 60).
    """
    latex.cargar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
    DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
    cemento.cargar_lotes([(Decimal("2"), en(3)), (Decimal("10"), en(60))], fecha=HOY)
    return latex, cemento


# ############################################################################
# 26. TAREA DIARIA DE LOS LOTES — RNF-05, RNF-10; D-162, D-278, D-713, D-719
# ############################################################################


class TestTareaDeLosLotes:
    def test_quita_los_vencidos_y_lo_anuncia(self, con_vencidos, anuncios):
        """[CP-1317]"""
        latex, cemento = con_vencidos

        revisar_lotes(fecha=en(4))

        assert (stock(latex), lotes_de(latex)) == (Decimal("20"), [(Decimal("20"), 60)])
        assert (stock(cemento), lotes_de(cemento)) == (Decimal("10"), [(Decimal("10"), 60)])
        assert sorted(anuncios, key=lambda datos: datos["detalle"]) == [
            anuncio("Vencimiento de lotes", '"Bolsa de cemento 25 kg": 2 unidades vencidas'),
            anuncio("Vencimiento de lotes", '"Latex interior 4 L": 10 unidades vencidas'),
        ]

    def test_sin_vencidos_o_dado_de_baja_no_hace_nada(self, latex, cemento, anuncios):
        """[CP-1318]"""
        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        cemento.cargar_lotes([(Decimal("2"), en(3)), (Decimal("10"), en(60))], fecha=HOY)
        ProductoEmpaquetado.objects.filter(pk=cemento.pk).update(baja=True)

        revisar_lotes(fecha=en(4))

        assert (stock(latex), lotes_de(latex)) == (Decimal("30"), [(Decimal("30"), 60)])
        assert (stock(cemento), lotes_de(cemento)) == (
            Decimal("12"),
            [(Decimal("2"), 3), (Decimal("10"), 60)],
        )
        assert anuncios == []

    def test_bajo_el_umbral_se_inicia_la_reposicion(
        self, latex, django_capture_on_commit_callbacks
    ):
        """[CP-525]"""
        from apps.proveedores.models import CatalogoPrecios, Consulta, Proveedor

        perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        CatalogoPrecios.objects.create(proveedor=perez).items.create(
            cod_prod_prov="L-4",
            nombre_producto="Latex interior 4 L",
            cod_producto=latex.cod_producto,
            precio_compra=Decimal("9000.00"),
        )
        # LAT004 tiene umbral 10: al vencer 25 unidades, quedan 5.
        latex.cargar_lotes([(Decimal("25"), en(3)), (Decimal("5"), en(60))], fecha=HOY)

        with django_capture_on_commit_callbacks(execute=True):
            revisar_lotes(fecha=en(4))

        assert stock(latex) == Decimal("5")
        # La consulta automática real, a Pérez, por la cantidad de reposición.
        consulta = Consulta.objects.get()
        assert consulta.es_automatica is True
        assert [
            (r.proveedor, r.items.get().producto, r.items.get().cant_solicitada)
            for r in consulta.respuestas.all()
        ] == [(perez, latex, latex.cant_reposicion)]

    def test_una_falla_no_frena_a_los_demas(self, con_vencidos, anuncios):
        """[CP-1319]"""
        latex, cemento = con_vencidos
        original = Producto.quitar_lotes_vencidos

        def quitar(producto, fecha=None):
            if producto.pk == latex.pk:
                raise DatabaseError("conexión perdida")
            return original(producto, fecha)

        with patch.object(Producto, "quitar_lotes_vencidos", quitar):
            revisar_lotes(fecha=en(4))

        assert (stock(latex), lotes_de(latex)) == (
            Decimal("30"),
            [(Decimal("10"), 3), (Decimal("20"), 60)],
        )
        assert (stock(cemento), lotes_de(cemento)) == (Decimal("10"), [(Decimal("10"), 60)])
        assert (
            anuncio(
                "Vencimiento de lotes", "Latex interior 4 L", exito=False, error="conexión perdida"
            )
            in anuncios
        )
        assert (
            anuncio("Vencimiento de lotes", '"Bolsa de cemento 25 kg": 2 unidades vencidas')
            in anuncios
        )

    def test_las_tareas_diarias_estan_programadas(self):
        """[CP-1320]"""

        def programadas(nombre):
            return [
                tarea["schedule"]
                for tarea in settings.CELERY_BEAT_SCHEDULE.values()
                if tarea["task"] == nombre
            ]

        assert programadas("apps.inventario.tasks.revisar_lotes") == [crontab(hour=0, minute=5)]
        assert programadas("apps.descuentos.tasks.revisar_descuentos") == [
            crontab(hour=0, minute=0)
        ]
