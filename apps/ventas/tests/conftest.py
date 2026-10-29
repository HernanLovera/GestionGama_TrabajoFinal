"""
Fixtures de las pruebas del módulo de Ventas — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/Ventas/pruebas/PRUEBAS_ventas_modelos.md). Los productos se crean con la
operación del alta de inventario (ProductoEmpaquetado.crear); los descuentos,
con las operaciones del modelo de descuentos. Los clientes se crean
directamente en la base: el módulo de clientes todavía no tiene operaciones
(D-314).
"""

from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

import pytest
from django.test import Client
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada

from apps.clientes.models import Cliente
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.usuarios.models import Usuario
from apps.ventas.models import ItemReserva, ItemVenta, Reserva, Venta


def momento(dia, hora, minuto=0):
    """Fecha y hora de octubre de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, 10, dia, hora, minuto))


def datos_venta(usuario, **cambios):
    """
    Datos válidos de una venta exitosa en efectivo, sin cliente ni reserva:
    subtotal 1000, descuento 100, total 900, ganancia 200 (costo 700).
    """
    datos = {
        "cod_venta": "VTA-00000001",
        "usuario": usuario,
        "cliente": None,
        "reserva": None,
        "fecha_hora": momento(26, 10, 30),
        "metodo_de_pago": "Efectivo",
        "subtotal": Decimal("1000.00"),
        "descuento_total": Decimal("100.00"),
        "precio_total": Decimal("900.00"),
        "ganancia": Decimal("200.00"),
        "perdida": Decimal("0.00"),
        "estado": "Exitosa",
        "comentario": None,
        "notas_anulacion": None,
        "razon_anulacion": None,
    }
    datos.update(cambios)
    return datos


def datos_item(producto, **cambios):
    """
    Datos válidos de un item sin descuento del producto: 10 unidades a
    100,00, subtotal 1000,00.
    """
    datos = {
        "producto": producto,
        "descuento": None,
        "cantidad": Decimal("10"),
        "precio_unit": Decimal("100.00"),
        "porcentaje_desc": 0,
        "sub_total": Decimal("1000.00"),
        "descuento_monto": Decimal("0.00"),
        "precio_total": Decimal("1000.00"),
        "nombre_producto": producto.nombre,
        "cod_producto": producto.cod_producto,
        "tipo_producto": producto.tipo_producto,
    }
    datos.update(cambios)
    return datos


def datos_reserva(cliente, **cambios):
    """Datos válidos de una reserva pendiente de precio total 800,00."""
    datos = {
        "cod_reserva": "RVA-00000001",
        "cliente": cliente,
        "fecha_hora": momento(26, 9),
        "precio_total": Decimal("800.00"),
        "estado": "Pendiente",
    }
    datos.update(cambios)
    return datos


@pytest.fixture
def cajero(db):
    """El usuario cajero1 (empleado)."""
    return Usuario.objects.create(email="cajero1@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(db):
    """El cliente Juan Pérez (DNI 30111222)."""
    return Cliente.objects.create(
        nombre_cliente="Juan",
        apellido_cliente="Pérez",
        dni_cliente="30111222",
        correo_cliente="juan.perez@correo.com",
        telefono_cliente="3794111222",
        baja=False,
    )


@pytest.fixture
def datos_paquete(db):
    """Datos válidos para dar de alta un producto empaquetado no expirable."""
    FormulaCalculo.obtener_formula()
    return {
        "nombre": "Tornillo 6 mm",
        "cod_producto": "TOR001",
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="B640"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="6 mm"),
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
def tornillo(datos_paquete):
    """TOR001, empaquetado activo por unidades."""
    return ProductoEmpaquetado.crear(**datos_paquete)


@pytest.fixture
def cemento(datos_paquete):
    """CEM001, empaquetado por peso (bolsa de 25 kg), fraccionable: su fraccionado es CEM001F."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=Decimal("12"),
            umbral_minimo=5,
        )
    )


@pytest.fixture
def cemento_fraccionado(cemento):
    """CEM001F, fraccionado por peso."""
    return cemento.producto_fraccionado


@pytest.fixture
def cable_fraccionado(datos_paquete):
    """CAB001F, fraccionado por unidades (de la caja CAB001)."""
    caja = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Caja de cable 100 m",
            cod_producto="CAB001",
            es_fraccionable=True,
            cod_fraccionable="CAB001F",
        )
    )
    return caja.producto_fraccionado


@pytest.fixture
def latex(datos_paquete):
    """LAT001, empaquetado expirable por unidades."""
    return ProductoEmpaquetado.crear(
        **dict(datos_paquete, nombre="Latex interior 4 L", cod_producto="LAT001", es_expirable=True)
    )


@pytest.fixture
def verano(tornillo):
    """Descuento por plazo "Verano" del 20 % sobre TOR001."""
    return DescPorPlazo.crear([tornillo], "Verano", 20, 1, 1, 31, 3)


@pytest.fixture
def liquidacion(latex):
    """Descuento por expiración "Liquidación látex" del 30 %, 5 días de anticipación, sobre LAT001."""
    return DescPorExpiracion.crear("Liquidación látex", 30, 5, latex)


@pytest.fixture
def venta(cajero):
    """La venta exitosa VTA-00000001 de cajero1."""
    return Venta.objects.create(**datos_venta(cajero))


@pytest.fixture
def reserva(cliente):
    """La reserva pendiente RVA-00000001 de Juan Pérez."""
    return Reserva.objects.create(**datos_reserva(cliente))


@pytest.fixture
def item_con_verano(venta, tornillo, verano):
    """Item de VTA-00000001: 10 unidades de TOR001 con "Verano" (20 %)."""
    return ItemVenta.objects.create(
        venta=venta,
        **datos_item(
            tornillo,
            descuento=verano,
            porcentaje_desc=20,
            descuento_monto=Decimal("200.00"),
            precio_total=Decimal("800.00"),
        ),
    )


@pytest.fixture
def item_de_reserva(reserva, tornillo):
    """Item de RVA-00000001: 10 unidades de TOR001, sin descuento."""
    return ItemReserva.objects.create(reserva=reserva, **datos_item(tornillo))


# ############################################################################
# PANTALLAS
# ############################################################################


def vender(usuario, cargas, cuando, metodo_de_pago="Efectivo", comentario=None):
    """Arma y registra una venta con lo cargado, en la fecha y hora indicadas."""
    _, items = Venta.armar(cargas, fecha=timezone.localdate(cuando))
    return Venta.registrar(usuario, items, metodo_de_pago, comentario, fecha_hora=cuando)


def nuevo_usuario(nombre, apellido, rol):
    """Un usuario activo, con su nombre. Sin contraseña: la sesión se inicia directamente."""
    return Usuario.objects.create(
        email=f"{nombre.lower()}@gama.com",
        first_name=nombre,
        last_name=apellido,
        rol=rol,
        is_active=True,
    )


@pytest.fixture
def ana(db):
    """Ana López, empleada."""
    return nuevo_usuario("Ana", "López", "empleado")


@pytest.fixture
def navegador(client, ana):
    """Cliente de pruebas con la sesión de Ana López."""
    client.force_login(ana)
    return client


@pytest.fixture
def navegador_sin_permiso(db):
    """Cliente de pruebas con la sesión de un rol sin el permiso de ver las ventas."""
    otro = Client()
    otro.force_login(nuevo_usuario("Carlos", "Gómez", "cajero"))
    return otro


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
def productos_de_pantalla(datos_paquete):
    """
    TOR001 (precio de compra 100,00, venta 224,00) con "Primavera" (20 %, del
    21/09 al 20/12), y CEM001F (89,60 el kg) de la bolsa CEM001 de 25 kg (precio
    de compra 1000,00), con 50 kg en stock.
    """
    tornillo = ProductoEmpaquetado.crear(**dict(datos_paquete, precio_compra=Decimal("100.00")))
    primavera = DescPorPlazo.crear([tornillo], "Primavera", 20, 21, 9, 20, 12)
    bolsa = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=Decimal("12"),
            umbral_minimo=5,
        )
    )
    _, fraccionado, _ = bolsa.fraccionar(2)
    return SimpleNamespace(tornillo=tornillo, primavera=primavera, cemento=fraccionado)


@pytest.fixture
def ventas_de_pantalla(ana, productos_de_pantalla):
    """
    Las ventas de la precondición común de las pantallas:
      VTA-00000001  27/10 10:30  Ana López    efectivo      2 TOR001     358,40  exitosa
      VTA-00000002  27/10 23:30  Bruno Díaz   Mercado Pago  2,5 kg CEM001F  224,00  exitosa
      VTA-00000003  28/10 09:15  Ana López    efectivo      1 TOR001     179,20  anulada
    Carla Ruiz (empleada) no tiene ventas.
    """
    bruno = nuevo_usuario("Bruno", "Díaz", "gerente")
    nuevo_usuario("Carla", "Ruiz", "empleado")
    primera = vender(
        ana, [("TOR001", Decimal("2"))], momento(27, 10, 30), comentario="Paga con billete grande"
    )
    segunda = vender(bruno, [("CEM001F", Decimal("2.5"))], momento(27, 23, 30), "Mercado Pago")
    tercera = vender(ana, [("TOR001", Decimal("1"))], momento(28, 9, 15))
    tercera.anular(
        "Devolución", "El cliente se arrepintió", fecha=timezone.localdate(momento(28, 9, 15))
    )
    return SimpleNamespace(primera=primera, segunda=segunda, tercera=tercera, bruno=bruno)
