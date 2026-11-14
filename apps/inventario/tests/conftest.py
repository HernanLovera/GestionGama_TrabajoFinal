"""
Fixtures de las pruebas del módulo de Inventario — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/pruebas/PRUEBAS_inventario_modelos.md). Los productos se crean con la
operación del dominio definida en los DSD (crear); las clasificaciones, con el
alta nativa de Django (objects.create), porque no tienen reglas propias de alta
(D-38).
"""

from decimal import Decimal

import pytest

from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)


@pytest.fixture
def formula(db):
    """
    Fórmula vigente con sus valores por defecto: IVA 21 % y ganancia 103 %
    (D-09). Factor = (21 + 103 + 100) / 100 = 2,24 (RF-06).
    """
    return FormulaCalculo.obtener_formula()


@pytest.fixture
def categoria(db):
    """Categoría raíz (sin padre)."""
    return Categoria.objects.create(nombre="Fijaciones")


@pytest.fixture
def marca(db):
    return Marca.objects.create(nombre="Bahco")


@pytest.fixture
def modelo(db):
    return Modelo.objects.create(nombre="B640")


@pytest.fixture
def tamano(db):
    return Tamano.objects.create(nombre="6x40 mm")


@pytest.fixture
def datos_paquete(formula, categoria, marca, modelo, tamano):
    """
    Datos válidos para dar de alta un producto empaquetado (CU-01 paso 2),
    para que cada prueba cambie solo el dato que le interesa.
    """
    return {
        "nombre": "Caja de tornillos 6x40",
        "cod_producto": "TOR001",
        "marca": marca,
        "modelo": modelo,
        "categoria": categoria,
        "tamano": tamano,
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
    """
    Empaquetado no fraccionable. Precio de compra 1000 × 2,24 = 2240,00.
    Stock 40 sobre umbral 10: "Stock ideal".
    """
    return ProductoEmpaquetado.crear(**dict(datos_paquete))


@pytest.fixture
def paquete_fraccionable(datos_paquete):
    """
    Empaquetado fraccionable medido por unidades, con 100 unidades por
    paquete. Su fraccionado vale 2240,00 / 100 = 22,40 la unidad.
    """
    datos = dict(
        datos_paquete,
        nombre="Caja de clavos 2 pulgadas",
        cod_producto="CLV001",
        es_fraccionable=True,
        cod_fraccionable="CLV001F",
    )
    return ProductoEmpaquetado.crear(**datos)


@pytest.fixture
def fraccionado(paquete_fraccionable):
    """Fraccionado (por unidades) creado junto con su paquete (CU-04)."""
    return paquete_fraccionable.producto_fraccionado


@pytest.fixture
def paquete_por_peso(datos_paquete):
    """
    Bolsa de cemento de 25 kg, fraccionable. Precio de compra 5000 × 2,24 =
    11200,00; su fraccionado vale 11200,00 / 25 = 448,00 el kilo.
    Su stock se cuenta en bolsas enteras (D-20).
    """
    datos = dict(
        datos_paquete,
        nombre="Bolsa de cemento 25 kg",
        cod_producto="CEM001",
        tipo_medicion="Peso",
        precio_compra=Decimal("5000.00"),
        cant_paquete=Decimal("25"),
        es_fraccionable=True,
        cod_fraccionable="CEM001F",
        cant_stock=Decimal("12"),
        umbral_minimo=5,
    )
    return ProductoEmpaquetado.crear(**datos)


@pytest.fixture
def fraccionado_por_peso(paquete_por_peso):
    """Fraccionado medido por peso: su stock admite hasta 2 decimales (kg)."""
    return paquete_por_peso.producto_fraccionado
