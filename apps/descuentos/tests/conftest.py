"""
Fixtures de las pruebas del módulo de Descuentos — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/Descuentos/pruebas/PRUEBAS_descuentos_modelos.md). Los productos se crean
con la operación del alta de inventario (ProductoEmpaquetado.crear); los
descuentos, con las operaciones del modelo de descuentos.

Los avisos de inventario a descuentos al disminuir el stock de un producto
expirable (DEP-07d) se simulan: son la frontera entre los dos módulos
(D-43) y estas pruebas no los ejercitan.
"""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)

# Fecha de referencia de las pruebas: las operaciones que dependen del día la
# reciben como dato.
HOY = date(2026, 10, 18)


@pytest.fixture(autouse=True)
def avisos_de_inventario():
    """
    El aviso de inventario a descuentos al disminuir el stock (DEP-07d), simulado.
    Las pruebas pueden consultar cada simulador (por ejemplo, para verificar que
    no se avisó).
    """
    with (patch("apps.inventario.models.descontar_unidades_de_lotes") as descuento,):
        yield SimpleNamespace(
            descontar_unidades_de_lotes=descuento,
        )


@pytest.fixture
def datos_paquete(db):
    """
    Datos válidos para dar de alta un producto empaquetado. Fórmula vigente por
    defecto (IVA 21 %, ganancia 103 %): precio de compra 1000 → venta 2240,00.
    """
    FormulaCalculo.obtener_formula()
    return {
        "nombre": "Caja de tornillos 6x40",
        "cod_producto": "TOR001",
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="B640"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="6x40 mm"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": False,
        "cant_paquete": Decimal("100"),
        "cant_reposicion": 20,
        "cant_stock": Decimal("40"),
        "umbral_minimo": 10,
    }


@pytest.fixture
def paquete(datos_paquete):
    """Empaquetado no expirable TOR001, stock 40, precio de venta 2240,00."""
    return ProductoEmpaquetado.crear(**datos_paquete)


@pytest.fixture
def otro_paquete(datos_paquete):
    """Empaquetado no expirable TOR002, stock 40, precio de venta 2240,00."""
    return ProductoEmpaquetado.crear(
        **dict(datos_paquete, nombre="Caja de tornillos 8x60", cod_producto="TOR002")
    )


@pytest.fixture
def paquete_expirable(datos_paquete):
    """Empaquetado expirable LAT004 (por unidades), stock 30, precio de venta 2240,00."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("30"),
        )
    )


@pytest.fixture
def paquete_expirable_por_peso(datos_paquete):
    """
    Bolsa de cemento de 25 kg (CEM001), expirable y fraccionable, stock 12 bolsas;
    su fraccionado CEM001F se mide por peso.
    """
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            es_expirable=True,
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=Decimal("12"),
            umbral_minimo=5,
        )
    )


@pytest.fixture
def fraccionado_por_peso(paquete_expirable_por_peso):
    """El fraccionado expirable CEM001F (por peso), con 37,5 kg en stock."""
    fraccionado = paquete_expirable_por_peso.producto_fraccionado
    type(fraccionado).objects.filter(pk=fraccionado.pk).update(cant_stock=Decimal("37.5"))
    fraccionado.refresh_from_db()
    return fraccionado


@pytest.fixture
def desc_plazo(paquete):
    """Descuento por plazo "Verano" del 20 %, del 01/01 al 31/03, sobre TOR001."""
    return DescPorPlazo.crear([paquete], "Verano", 20, 1, 1, 31, 3)


@pytest.fixture
def desc_expiracion(paquete_expirable):
    """Descuento por expiración "Vencimiento latex" del 25 %, 10 días de anticipación."""
    return DescPorExpiracion.crear("Vencimiento latex", 25, 10, paquete_expirable)
