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

from contextlib import contextmanager
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from freezegun import freeze_time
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
from apps.ventas.models import ItemReserva, ItemVenta, Reserva, Venta
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol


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
        "fecha_hora_anulacion": None,
        "perdida_anulacion": Decimal("0.00"),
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
    """
    Datos válidos de una reserva pendiente: subtotal 1000,00, descuento total
    200,00 y precio total 800,00.
    """
    datos = {
        "cod_reserva": "RVA-00000001",
        "cliente": cliente,
        "fecha_hora_reservado": momento(26, 9),
        "fecha_hora_finalizacion": None,
        "subtotal": Decimal("1000.00"),
        "descuento_total": Decimal("200.00"),
        "precio_total": Decimal("800.00"),
        "estado": "Pendiente",
    }
    datos.update(cambios)
    # Una reserva confirmada o anulada tiene su fecha de finalización (D-1054):
    # si no se indica, una hora después de hecha.
    if datos["estado"] != "Pendiente" and datos["fecha_hora_finalizacion"] is None:
        datos["fecha_hora_finalizacion"] = datos["fecha_hora_reservado"] + timedelta(hours=1)
    return datos


@pytest.fixture
def cajero(db):
    """El usuario cajero1 (empleado)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")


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
    """
    Un usuario activo, con su nombre y un rol: "gerente", "empleado" o "cajero"
    (un rol real sin el permiso de ver las ventas, D-578). La sesión se inicia
    directamente.
    """
    if rol == "cajero":
        roles = [rol_sin_permiso("ventas.ver_ventas")]
    else:
        roles = Rol.objects.filter(pk={"gerente": 1, "empleado": 2}[rol])
    return crear_usuario(
        roles=roles,
        correo_usuario=f"{nombre.lower()}@gama.com",
        nombre_usuario=nombre,
        apellido_usuario=apellido,
    )


@contextmanager
def sin_permiso(usuario, permiso):
    """
    Mientras dura el bloque, el usuario tiene un rol con los demás permisos del
    Empleado, pero no este (D-578).
    """
    roles = list(usuario.roles.all())
    rol = rol_sin_permiso(permiso)
    usuario.roles.set([rol])
    yield
    usuario.roles.set(roles)
    rol.delete()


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
      VTA-00000003  28/10 09:15  Ana López    efectivo      1 TOR001     179,20  anulada el 28/10 09:30
    Carla Ruiz (empleada) no tiene ventas.
    """
    bruno = nuevo_usuario("Bruno", "Díaz", "gerente")
    nuevo_usuario("Carla", "Ruiz", "empleado")
    primera = vender(
        ana, [("TOR001", Decimal("2"))], momento(27, 10, 30), comentario="Paga con billete grande"
    )
    segunda = vender(bruno, [("CEM001F", Decimal("2.5"))], momento(27, 23, 30), "Mercado Pago")
    tercera = vender(ana, [("TOR001", Decimal("1"))], momento(28, 9, 15))
    with freeze_time(momento(28, 9, 30)):  # la fecha de anulación es la del momento (D-1052)
        tercera.anular(
            "Devolución", "El cliente se arrepintió", fecha=timezone.localdate(momento(28, 9, 15))
        )
    return SimpleNamespace(primera=primera, segunda=segunda, tercera=tercera, bruno=bruno)


# ############################################################################
# PANTALLA DE RESERVAS
# ############################################################################


def en_noviembre(dia, hora, minuto=0):
    """Fecha y hora de noviembre de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, 11, dia, hora, minuto))


def nuevo_cliente(nombre, apellido, dni, baja=False):
    """Un cliente creado directamente en la base (D-314)."""
    return Cliente.objects.create(
        nombre_cliente=nombre,
        apellido_cliente=apellido,
        dni_cliente=dni,
        correo_cliente=f"{nombre.lower()}@correo.com",
        telefono_cliente=f"3794{dni[-6:]}",
        baja=baja,
    )


def reservar(numero, cliente, cuando, estado, cargas, finalizada=None):
    """
    Guarda directamente en la base la reserva RVA-<numero> con sus items: cada
    carga es (producto, descuento o None, cantidad), al precio de venta del
    producto, con los datos del producto copiados y los importes que cuadran
    (D-301, D-322, D-399). Todavía no hay una operación que cree reservas. Una
    confirmada o anulada lleva su fecha de finalización (D-1054): la indicada
    o, si no, una hora después de hecha.
    """
    centavos = Decimal("0.01")
    items = []
    for producto, descuento, cantidad in cargas:
        porcentaje = descuento.porcentaje_desc if descuento else 0
        sub_total = (producto.precio_venta * cantidad).quantize(centavos, rounding=ROUND_HALF_UP)
        monto = (sub_total * porcentaje / 100).quantize(centavos, rounding=ROUND_HALF_UP)
        items.append(
            {
                "producto": producto,
                "descuento": descuento,
                "cantidad": cantidad,
                "precio_unit": producto.precio_venta,
                "porcentaje_desc": porcentaje,
                "sub_total": sub_total,
                "descuento_monto": monto,
                "precio_total": sub_total - monto,
                "nombre_producto": producto.nombre,
                "cod_producto": producto.cod_producto,
                "tipo_producto": producto.tipo_producto,
            }
        )
    subtotal = sum((item["sub_total"] for item in items), Decimal("0.00"))
    descuento_total = sum((item["descuento_monto"] for item in items), Decimal("0.00"))
    reserva = Reserva.objects.create(
        cod_reserva=f"RVA-{numero:08d}",
        cliente=cliente,
        fecha_hora_reservado=cuando,
        fecha_hora_finalizacion=(
            None if estado == "Pendiente" else finalizada or cuando + timedelta(hours=1)
        ),
        subtotal=subtotal,
        descuento_total=descuento_total,
        precio_total=subtotal - descuento_total,
        estado=estado,
    )
    for item in items:
        ItemReserva.objects.create(reserva=reserva, **item)
    return reserva


@pytest.fixture
def reservas_de_pantalla(ana, cliente, productos_de_pantalla):
    """
    Las reservas de la precondición común de la pestaña de reservas:
      RVA-00000001  03/11 10:00  Juan Pérez   pendiente   2 TOR001 (Primavera)          358,40
      RVA-00000002  04/11 18:30  María Gómez  confirmada  2,5 kg CEM001F                 224,00  (el 04/11 19:00)
      RVA-00000003  05/11 09:15  Juan Pérez   anulada     1 TOR001 (Primavera)          179,20  (el 05/11 10:00)
      RVA-00000004  05/11 11:00  Luis Acosta  pendiente   1 TOR001 (Primavera) + 1 kg CEM001F  268,80
    Luis Acosta está dado de baja; Pedro Díaz no tiene reservas.
    """
    tornillo = productos_de_pantalla.tornillo
    primavera = productos_de_pantalla.primavera
    cemento = productos_de_pantalla.cemento
    maria = nuevo_cliente("María", "Gómez", "28999888")
    luis = nuevo_cliente("Luis", "Acosta", "25444555", baja=True)
    pedro = nuevo_cliente("Pedro", "Díaz", "33666777")
    primera = reservar(
        1, cliente, en_noviembre(4, 10), "Pendiente", [(tornillo, primavera, Decimal("2"))]
    )
    segunda = reservar(
        2,
        maria,
        en_noviembre(4, 18, 30),
        "Confirmada",
        [(cemento, None, Decimal("2.5"))],
        finalizada=en_noviembre(4, 19),
    )
    tercera = reservar(
        3,
        cliente,
        en_noviembre(5, 9, 15),
        "Anulada",
        [(tornillo, primavera, Decimal("1"))],
        finalizada=en_noviembre(5, 10),
    )
    cuarta = reservar(
        4,
        luis,
        en_noviembre(5, 11),
        "Pendiente",
        [(tornillo, primavera, Decimal("1")), (cemento, None, Decimal("1"))],
    )
    return SimpleNamespace(
        primera=primera,
        segunda=segunda,
        tercera=tercera,
        cuarta=cuarta,
        juan=cliente,
        maria=maria,
        luis=luis,
        pedro=pedro,
    )


# ############################################################################
# LAS RESERVAS DE LAS PROMOCIONES (pasos 10b y 10c): los datos de CP-948 en
# adelante. Las reservas se guardan directamente en la base, con los importes
# que calcula el alta desde el enlace (D-479).
# ############################################################################


def sin_avisos_de_promocion():
    """Las operaciones de los descuentos no piden el aviso de la promoción."""
    return patch("apps.clientes.servicios.notificar_promocion")


def guardar_reserva_de_promocion(numero, cliente, renglones):
    """
    Guarda la reserva pendiente RVA-<numero> del cliente, del 10/11/2026 a las
    09:00: cada renglón es (producto, descuento, cantidad, fecha del lote o None).
    """
    items = []
    for producto, descuento, cantidad, lote in renglones:
        cantidad = Decimal(cantidad)
        sub_total = (producto.precio_venta * cantidad).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        monto = (sub_total * descuento.porcentaje_desc / 100).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        items.append(
            ItemReserva(
                producto=producto,
                descuento=descuento,
                cantidad=cantidad,
                precio_unit=producto.precio_venta,
                porcentaje_desc=descuento.porcentaje_desc,
                sub_total=sub_total,
                descuento_monto=monto,
                precio_total=sub_total - monto,
                nombre_producto=producto.nombre,
                cod_producto=producto.cod_producto,
                tipo_producto=producto.tipo_producto,
                fecha_expiracion_lote=lote,
            )
        )
    subtotal = sum(item.sub_total for item in items)
    descuento_total = sum(item.descuento_monto for item in items)
    reserva = Reserva.objects.create(
        cod_reserva=f"RVA-{numero:08d}",
        cliente=cliente,
        subtotal=subtotal,
        descuento_total=descuento_total,
        precio_total=subtotal - descuento_total,
        fecha_hora_reservado=en_noviembre(10, 9),
        estado=Reserva.Estado.PENDIENTE,
    )
    for item in items:
        item.reserva = reserva
        item.save()
    return reserva


@pytest.fixture
def reservas_de_promociones(db):
    """
    Carlos Benítez; TOR001 "Caja de tornillos 6x40" (2240,00, stock 30) en el
    plazo Verano (20 %, del 01/11 al 11/11); LAT004 "Latex interior 4 L"
    (2240,00, stock 60) con Vencimiento latex (25 %, 10 días) y lotes de 10
    (12/11/2026), 20 (15/11/2026) y 30 (30/12/2026); y las reservas pendientes
    RVA-00000001 (TOR001 2), RVA-00000002 (LAT004 10 del lote del 12/11 y 5 del
    15/11) y RVA-00000003 (LAT004 2 del lote del 15/11).
    """
    FormulaCalculo.obtener_formula()
    paquete = {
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
        "cant_stock": Decimal("30"),
        "umbral_minimo": 5,
    }
    carlos = Cliente.crear(
        "Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100"
    )
    tornillos = ProductoEmpaquetado.crear(**paquete)
    latex = ProductoEmpaquetado.crear(
        **dict(
            paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("60"),
        )
    )
    with sin_avisos_de_promocion():
        verano = DescPorPlazo.crear([tornillos], "Verano", 20, 1, 11, 11, 11)
        vencimiento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        vencimiento.producto.cargar_lotes(
            [
                (Decimal("10"), date(2026, 11, 12)),
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("30"), date(2026, 12, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
    primera = guardar_reserva_de_promocion(1, carlos, [(tornillos, verano, "2", None)])
    segunda = guardar_reserva_de_promocion(
        2,
        carlos,
        [
            (latex, vencimiento, "10", date(2026, 11, 12)),
            (latex, vencimiento, "5", date(2026, 11, 15)),
        ],
    )
    tercera = guardar_reserva_de_promocion(
        3, carlos, [(latex, vencimiento, "2", date(2026, 11, 15))]
    )
    return SimpleNamespace(
        carlos=carlos,
        tornillos=tornillos,
        latex=latex,
        verano=verano,
        vencimiento=vencimiento,
        primera=primera,
        segunda=segunda,
        tercera=tercera,
        paquete=paquete,
    )
