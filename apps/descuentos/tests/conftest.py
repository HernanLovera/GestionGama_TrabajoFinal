"""
Fixtures compartidas por los tests del módulo de Descuentos — Gestión Gama.

pytest descubre este archivo solo: cualquier test dentro de este paquete puede
pedir estas fixtures por nombre, sin importarlas.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model

from apps.descuentos.models import (
    DescuentoExpiracion,
    DescuentoNormal,
    DescuentoPlazo,
    Lote,
)
from apps.inventario.models import (
    CategoriaProducto,
    FormulaCalculo,
    ProductoEmpaquetado,
    ProductoFraccionado,
)

Usuario = get_user_model()

CLAVE = "clave-segura-123"


@pytest.fixture
def formula(db):
    """
    Fórmula de cálculo con los valores por defecto del negocio.

    IVA 21% y ganancia 103% dan un factor de 2,24. Con un precio de compra de
    1000, el de venta queda en 2240,00: es la referencia de todos los tests de
    precios rebajados.
    """
    calculo = FormulaCalculo.obtener()
    calculo.iva = 21
    calculo.ganancia = 103
    calculo.save()
    return calculo


@pytest.fixture
def categoria(db):
    """Categoría de prueba para asignar a los productos."""
    return CategoriaProducto.objects.create(nombre="Construccion")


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
def cliente_logueado(client, gerente):
    """Cliente de pruebas con una sesión de gerente ya iniciada."""
    client.force_login(gerente)
    return client


@pytest.fixture
def producto(db, formula, categoria):
    """
    Producto empaquetado sin vencimiento.

    Precio de venta 2240,00 y 100 unidades en stock: con un 25% de descuento
    queda en 1680,00, un número exacto que no depende del redondeo.
    """
    return ProductoEmpaquetado.objects.create(
        codigo="HRM-0001",
        nombre="Martillo carpintero 500 g",
        marca="Stanley",
        modelo="S-500",
        categoria=categoria,
        tamano="500 g",
        precio_compra=Decimal("1000.00"),
        medicion="unidades",
        cantidad_por_paquete=Decimal("1"),
        es_fraccionable=False,
        es_expirable=False,
        cantidad_stock=100,
        umbral_minimo=20,
    )


@pytest.fixture
def producto_expirable(db, formula, categoria):
    """
    Producto empaquetado con fecha de vencimiento.

    Es el único que puede recibir un descuento por expiración. Tiene 30
    unidades: un número chico a propósito, para que los tests del límite de
    stock en los lotes sean legibles.
    """
    return ProductoEmpaquetado.objects.create(
        codigo="CON-0001",
        nombre="Bolsa de cemento 50 kg",
        marca="Loma Negra",
        modelo="LN-50",
        categoria=categoria,
        tamano="50 kg",
        precio_compra=Decimal("1000.00"),
        medicion="peso",
        cantidad_por_paquete=Decimal("1"),
        es_fraccionable=False,
        es_expirable=True,
        cantidad_stock=30,
        umbral_minimo=10,
    )


@pytest.fixture
def paquete_fraccionable(db, formula, categoria):
    """Producto empaquetado que admite fraccionamiento y vence."""
    return ProductoEmpaquetado.objects.create(
        codigo="CON-0002",
        nombre="Bolsa de cal 25 kg",
        marca="Generica",
        modelo="G-25",
        categoria=categoria,
        tamano="25 kg",
        precio_compra=Decimal("1000.00"),
        medicion="peso",
        cantidad_por_paquete=Decimal("25"),
        es_fraccionable=True,
        es_expirable=True,
        cantidad_stock=40,
        umbral_minimo=10,
    )


@pytest.fixture
def fraccionado(db, paquete_fraccionable):
    """Producto fraccionado derivado del paquete fraccionable."""
    return ProductoFraccionado.crear_desde_paquete(paquete_fraccionable, "CON-0002-F")


@pytest.fixture
def descuento_normal(db, producto):
    """Descuento normal del 25% sobre el producto de prueba."""
    return DescuentoNormal.objects.create(
        nombre="Promo martillos",
        porcentaje=25,
        producto_empaquetado=producto,
        activo=True,
    )


@pytest.fixture
def descuento_plazo(db, producto):
    """
    Plazo de descuento de junio a agosto, con un producto asignado.

    Es un rango dentro del mismo año, que es el caso habitual.
    """
    descuento = DescuentoPlazo.objects.create(
        nombre="Liquidacion invierno",
        porcentaje=15,
        dia_inicio=1,
        mes_inicio=6,
        dia_fin=31,
        mes_fin=8,
        activo=True,
    )
    descuento.productos_empaquetados.add(producto)
    return descuento


@pytest.fixture
def descuento_expiracion(db, producto_expirable):
    """Descuento por expiración sin lotes, sobre el producto que vence."""
    return DescuentoExpiracion.objects.create(
        nombre="Cemento proximo a vencer",
        porcentaje=20,
        dias_anticipacion=30,
        producto_empaquetado=producto_expirable,
    )


@pytest.fixture
def lote(db, descuento_expiracion):
    """
    Lote que vence en diez días.

    Cae dentro de la ventana de treinta días del descuento, así que sirve para
    verificar que este se considere aplicándose.
    """
    return Lote.objects.create(
        descuento=descuento_expiracion,
        fecha_expiracion=date.today() + timedelta(days=10),
        cantidad=10,
    )
