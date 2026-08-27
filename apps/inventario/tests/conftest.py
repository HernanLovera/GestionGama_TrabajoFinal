"""
Fixtures compartidas por los tests del módulo de Inventario — Gestión Gama.

pytest descubre este archivo solo: cualquier test dentro de este paquete puede
pedir estas fixtures por nombre, sin importarlas.
"""

from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model

from apps.inventario.models import (
    CategoriaProducto,
    FormulaCalculo,
    ProductoEmpaquetado,
    ProductoFraccionado,
)

Usuario = get_user_model()

# Contraseña compartida por los usuarios de prueba. Se define como constante
# para que los tests que verifican la confirmación por contraseña puedan
# referirse a ella sin repetir el literal.
CLAVE = "clave-segura-123"


@pytest.fixture
def formula(db):
    """
    Fórmula de cálculo con los valores por defecto del negocio.

    IVA 21% y ganancia 103% dan un factor de 2,24. Se eligieron esos valores y
    no unos redondos a propósito: un factor de 2 haría pasar por correcto un
    cálculo que multiplicara por el IVA en lugar de por el factor completo.
    """
    calculo = FormulaCalculo.obtener()
    calculo.iva = 21
    calculo.ganancia = 103
    calculo.save()
    return calculo


@pytest.fixture
def categoria(db):
    """Categoría de prueba para asignar a los productos."""
    return CategoriaProducto.objects.create(nombre="Fijaciones")


@pytest.fixture
def gerente(db):
    """Usuario con rol gerente, activo y con acceso a todo el sistema."""
    return Usuario.objects.create_user(
        email="gerente@gama.test",
        password=CLAVE,
        first_name="Gabriela",
        last_name="Marino",
        rol="gerente",
        is_active=True,
    )


@pytest.fixture
def empleado(db):
    """Usuario con rol empleado, sin acceso a las pantallas de administración."""
    return Usuario.objects.create_user(
        email="empleado@gama.test",
        password=CLAVE,
        first_name="Ernesto",
        last_name="Paz",
        rol="empleado",
        is_active=True,
    )


@pytest.fixture
def cliente_logueado(client, gerente):
    """Cliente de pruebas con una sesión de gerente ya iniciada."""
    client.force_login(gerente)
    return client


@pytest.fixture
def paquete(db, formula, categoria):
    """
    Producto empaquetado no fraccionable.

    Con precio de compra 1000 y factor 2,24, su precio de venta debe quedar en
    2240,00. Ese número es la referencia de casi todos los tests de precios.
    """
    return ProductoEmpaquetado.objects.create(
        codigo="FIJ-0001",
        nombre="Caja de tornillos 6x40 mm",
        marca="Bahco",
        modelo="B-640",
        categoria=categoria,
        tamano="6x40 mm",
        precio_compra=Decimal("1000.00"),
        medicion="unidades",
        cantidad_por_paquete=Decimal("50"),
        es_fraccionable=False,
        cantidad_stock=100,
        umbral_minimo=30,
    )


@pytest.fixture
def paquete_fraccionable(db, formula, categoria):
    """
    Producto empaquetado que admite fraccionamiento.

    El contenido es 100 para que la división del precio dé un valor exacto y
    los tests de propagación no dependan del redondeo.
    """
    return ProductoEmpaquetado.objects.create(
        codigo="FIJ-0002",
        nombre="Caja de clavos 2 pulgadas",
        marca="Stanley",
        modelo="S-200",
        categoria=categoria,
        tamano='2"',
        precio_compra=Decimal("1000.00"),
        medicion="unidades",
        cantidad_por_paquete=Decimal("100"),
        es_fraccionable=True,
        cantidad_stock=40,
        umbral_minimo=10,
    )


@pytest.fixture
def fraccionado(db, paquete_fraccionable):
    """Producto fraccionado derivado del paquete fraccionable."""
    return ProductoFraccionado.crear_desde_paquete(paquete_fraccionable, "FIJ-0002-F")
