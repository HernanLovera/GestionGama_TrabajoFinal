"""
Fixtures de las pruebas del módulo de Clientes — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/Clientes/pruebas/PRUEBAS_clientes_modelos.md). Las reservas y las ventas
se crean directamente en la base: su alta se implementa en otros pasos (D-433).
"""

import hashlib
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.utils import timezone

from apps.clientes.models import Cliente, EnlaceReserva
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.ventas.models import Reserva, Venta
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

# Datos válidos del alta (CU-109): nombre, apellido, DNI, correo y teléfono.
DATOS_VALIDOS = {
    "nombre": "Juan",
    "apellido": "Pérez",
    "dni": "30123456",
    "correo": "juan.perez@gmail.com",
    "telefono": "3874123456",
}


def momento(dia, hora):
    """Fecha y hora de octubre de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, 10, dia, hora))


def guardar_cliente(nombre, apellido, dni, correo, telefono, baja=False):
    """Guarda un cliente directamente en la base, sin validar."""
    return Cliente.objects.create(
        nombre_cliente=nombre,
        apellido_cliente=apellido,
        dni_cliente=dni,
        correo_cliente=correo,
        telefono_cliente=telefono,
        baja=baja,
    )


def reservar(cliente, numero, estado):
    """
    Guarda directamente en la base la reserva RVA-<numero> del cliente, con ese
    estado; si no está pendiente, finalizada una hora después (D-1054).
    """
    return Reserva.objects.create(
        cod_reserva=f"RVA-{numero:08d}",
        cliente=cliente,
        fecha_hora_reservado=momento(26, 9),
        fecha_hora_finalizacion=None if estado == "Pendiente" else momento(26, 10),
        subtotal=Decimal("1000.00"),
        descuento_total=Decimal("200.00"),
        precio_total=Decimal("800.00"),
        estado=estado,
    )


@pytest.fixture
def perez(db):
    """El cliente activo Pérez, Juan (DNI 30123456)."""
    return guardar_cliente("Juan", "Pérez", "30123456", "juan.perez@gmail.com", "3874123456")


@pytest.fixture
def gomez(db):
    """El cliente Gómez, Ana (DNI 28111222), dado de baja."""
    return guardar_cliente(
        "Ana", "Gómez", "28111222", "ana.gomez@gmail.com", "3814111222", baja=True
    )


@pytest.fixture
def lopez(db):
    """El cliente activo López, María (DNI 31555666)."""
    return guardar_cliente("María", "López", "31555666", "maria.lopez@gmail.com", "3815000111")


@pytest.fixture
def venta_de(db):
    """Guarda directamente en la base la venta VTA-00000001 del cliente."""

    def guardar(cliente):
        cajero = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")
        return Venta.objects.create(
            cod_venta="VTA-00000001",
            usuario=cajero,
            cliente=cliente,
            reserva=None,
            fecha_hora=momento(26, 10),
            metodo_de_pago="Efectivo",
            subtotal=Decimal("1000.00"),
            descuento_total=Decimal("100.00"),
            precio_total=Decimal("900.00"),
            ganancia=Decimal("200.00"),
            perdida=Decimal("0.00"),
            estado="Exitosa",
        )

    return guardar


# ############################################################################
# PASO 5: LA RESERVA DEL CLIENTE DESDE EL ENLACE (D-465 a D-481)
#
# Los datos de los casos CP-908 a CP-934. Los enlaces se guardan con un código
# conocido por la prueba: la base guarda su huella SHA-256 (D-459, D-478).
# Las altas y cargas de los descuentos no piden el aviso a los clientes: eso se
# prueba en el paso 4.
# ############################################################################

CODIGO_VERANO = "codigo-de-prueba-del-enlace-de-verano"
CODIGO_LATEX = "codigo-de-prueba-del-enlace-de-latex"
CODIGO_CEMENTO = "codigo-de-prueba-del-enlace-de-cemento"


def en_hora(anio, mes, dia, hora, minuto=0):
    """Fecha y hora en la zona horaria del sistema."""
    return timezone.make_aware(datetime(anio, mes, dia, hora, minuto))


def huella(codigo):
    return hashlib.sha256(codigo.encode()).hexdigest()


def guardar_enlace(cliente, descuento, codigo, envio, enviado=True):
    """Guarda en la base el enlace de reserva del cliente para el descuento."""
    return EnlaceReserva.objects.create(
        cliente=cliente,
        descuento=descuento,
        codigo_enlace=huella(codigo),
        fecha_hora_envio=envio,
        enviado=enviado,
    )


def sin_avisos():
    """Las operaciones de los descuentos no piden el aviso a los clientes."""
    return patch("apps.clientes.servicios.notificar_promocion")


def cambiar_producto(producto, **datos):
    """Cambia datos del producto directamente en la base."""
    type(producto).objects.filter(pk=producto.pk).update(**datos)
    producto.refresh_from_db()


@pytest.fixture
def datos_tornillos(db):
    """Datos de un empaquetado: precio de compra 1000, venta 2240,00 (factor 2,24)."""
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
def carlos(db):
    """El cliente activo "Benítez, Carlos" (DNI 28456789)."""
    return Cliente.crear("Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100")


@pytest.fixture
def verano(datos_tornillos, carlos):
    """
    El plazo activo "Verano" (20 %, del 01/01 al 31/03) con TOR001 (2240,00,
    stock 30) y TOR002 (1050,32, stock 12), y el enlace de Carlos Benítez,
    enviado el 15/02/2026 a las 09:00.
    """
    tornillos = ProductoEmpaquetado.crear(**datos_tornillos)
    otros = ProductoEmpaquetado.crear(
        **dict(datos_tornillos, nombre="Caja de tornillos 8x60", cod_producto="TOR002")
    )
    cambiar_producto(tornillos, cant_stock=Decimal("30"))
    cambiar_producto(otros, cant_stock=Decimal("12"), precio_venta=Decimal("1050.32"))
    with sin_avisos():
        plazo = DescPorPlazo.crear([tornillos, otros], "Verano", 20, 1, 1, 31, 3)
    guardar_enlace(carlos, plazo, CODIGO_VERANO, en_hora(2026, 2, 15, 9))
    return plazo


@pytest.fixture
def latex(datos_tornillos, carlos):
    """
    LAT004 "Latex interior 4 L" (2240,00, stock 60) con "Vencimiento latex" (25 %,
    10 días) y lotes de 20 (15/11/2026), 10 (12/11/2026) y 30 (30/12/2026), y el
    enlace de Carlos Benítez, enviado el 10/11/2026 a las 09:00.
    """
    producto = ProductoEmpaquetado.crear(
        **dict(
            datos_tornillos,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("60"),
        )
    )
    with sin_avisos():
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, producto)
        descuento.producto.cargar_lotes(
            [
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("10"), date(2026, 11, 12)),
                (Decimal("30"), date(2026, 12, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
    guardar_enlace(carlos, descuento, CODIGO_LATEX, en_hora(2026, 11, 10, 9))
    return descuento


@pytest.fixture
def cemento(datos_tornillos, carlos):
    """
    CEM001F "Bolsa de cemento 25 kg - a granel" (por peso, 89,60 el kg, 100 kg)
    con "Vto cemento suelto" (40 %, 5 días) y lotes de 37,5 kg (12/11/2026) y
    62,5 kg (30/12/2026), y el enlace de Carlos Benítez, enviado el 10/11/2026
    a las 09:00.
    """
    bolsa = ProductoEmpaquetado.crear(
        **dict(
            datos_tornillos,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            es_expirable=True,
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=Decimal("12"),
        )
    )
    suelto = bolsa.producto_fraccionado
    cambiar_producto(suelto, cant_stock=Decimal("100"))
    with sin_avisos():
        descuento = DescPorExpiracion.crear("Vto cemento suelto", 40, 5, suelto)
        descuento.producto.cargar_lotes(
            [(Decimal("37.5"), date(2026, 11, 12)), (Decimal("62.5"), date(2026, 12, 30))],
            fecha=date(2026, 11, 10),
        )
    guardar_enlace(carlos, descuento, CODIGO_CEMENTO, en_hora(2026, 11, 10, 9))
    return descuento
