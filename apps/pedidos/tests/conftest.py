"""
Fixtures de las pruebas del módulo de Pedidos — Gestión Gama.

Construidas a partir de la documentación del proyecto (TF, modelo relacional
y decisiones del autor registradas en
docs/Pedidos/pruebas/PRUEBAS_pedidos_modelos.md). Los pedidos se guardan
directamente en la base: su creación, con el correo al proveedor, es del paso
3 (D-999). Los catálogos de los proveedores también se guardan directamente:
su carga es del módulo de proveedores.
"""

from datetime import datetime
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.pedidos.models import ItemPedido, Pedido
from apps.proveedores.models import CatalogoPrecios, ItemCatalogoPrecios, Proveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario


def en_hora(dia, hora, minuto=0):
    """Fecha y hora de noviembre de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, 11, dia, hora, minuto))


def datos_pedido(proveedor, usuario, /, numero=1, **cambios):
    """
    Datos válidos del pedido manual PED-<numero> del usuario al proveedor,
    pendiente, creado el 19/11/2026 a las 09:00.
    """
    datos = {
        "cod_pedido": f"PED-{numero:08d}",
        "usuario": usuario,
        "es_automatico": False,
        "proveedor": proveedor,
        "estado_pedido": "Pendiente",
        "fecha_hora_creacion": en_hora(19, 9),
        "fecha_hora_finalizacion": None,
        "razon_rechazo": "",
        "aclaracion_rechazo": "",
        "consulta": None,
    }
    datos.update(cambios)
    return datos


def guardar_pedido(proveedor, usuario, productos=(), /, numero=1, **cambios):
    """
    Guarda directamente en la base el pedido, con sus productos: pares de
    (producto, cantidad, precio total).
    """
    pedido = Pedido.objects.create(**datos_pedido(proveedor, usuario, numero=numero, **cambios))
    for producto, cantidad, precio in productos:
        ItemPedido.objects.create(
            pedido=pedido, producto=producto, cantidad=cantidad, precio_total_compra=precio
        )
    return pedido


# Un pedido ya finalizado (D-993).
RECIBIDO = {"estado_pedido": "Recibido", "fecha_hora_finalizacion": en_hora(19, 15)}
RECHAZADO = {
    "estado_pedido": "Rechazado",
    "fecha_hora_finalizacion": en_hora(19, 15),
    "razon_rechazo": "Otro",
}


@pytest.fixture
def productos(db):
    """
    Los empaquetados MAR001 "Martillo carpintero" (stock 5, umbral 10,
    reposición 20; con su fraccionado MAR001F), CLV001 "Caja de clavos 2
    pulgadas" (stock 30, umbral 10) y PIN001 "Pintura látex interior 4 L" (que
    vence; stock 0, umbral 5).
    """
    FormulaCalculo.obtener_formula()
    clasificaciones = {
        "marca": Marca.objects.create(nombre="Stanley"),
        "modelo": Modelo.objects.create(nombre="STHT"),
        "categoria": Categoria.objects.create(nombre="Herramientas"),
        "tamano": Tamano.objects.create(nombre="Mediano"),
    }
    comunes = {
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "cant_reposicion": 20,
        **clasificaciones,
    }
    return {
        "martillo": ProductoEmpaquetado.crear(
            nombre="Martillo carpintero",
            cod_producto="MAR001",
            es_fraccionable=True,
            cod_fraccionable="MAR001F",
            es_expirable=False,
            cant_paquete=Decimal("10"),
            cant_stock=Decimal("5"),
            umbral_minimo=10,
            **comunes,
        ),
        "clavos": ProductoEmpaquetado.crear(
            nombre="Caja de clavos 2 pulgadas",
            cod_producto="CLV001",
            es_fraccionable=False,
            es_expirable=False,
            cant_paquete=Decimal("1"),
            cant_stock=Decimal("30"),
            umbral_minimo=10,
            **comunes,
        ),
        "pintura": ProductoEmpaquetado.crear(
            nombre="Pintura látex interior 4 L",
            cod_producto="PIN001",
            es_fraccionable=False,
            es_expirable=True,
            cant_paquete=Decimal("1"),
            cant_stock=Decimal("0"),
            umbral_minimo=5,
            **comunes,
        ),
    }


@pytest.fixture
def perez(db):
    return Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")


@pytest.fixture
def lopez(db):
    return Proveedor.crear("López Herramientas", "contacto@lopez.com", "", "")


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez (gerente@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def pedido_uno(productos, perez, gerente):
    """PED-00000001 de la gerente a Pérez, Pendiente: 20 MAR001 (190.000,00) y 4 PIN001 (48.000,00)."""
    return guardar_pedido(
        perez,
        gerente,
        [
            (productos["martillo"], 20, Decimal("190000.00")),
            (productos["pintura"], 4, Decimal("48000.00")),
        ],
    )


def guardar_catalogo(proveedor, filas):
    """
    Guarda directamente en la base el catálogo del proveedor, con esas filas:
    (código del proveedor, nombre, código del sistema, precio). Devuelve las
    filas por el código del proveedor.
    """
    catalogo = CatalogoPrecios.objects.create(proveedor=proveedor)
    return {
        codigo: ItemCatalogoPrecios.objects.create(
            catalogo=catalogo,
            cod_prod_prov=codigo,
            nombre_producto=nombre,
            cod_producto=cod_producto,
            precio_compra=Decimal(precio),
        )
        for codigo, nombre, cod_producto, precio in filas
    }


@pytest.fixture
def catalogos(productos, perez, lopez):
    """
    Los catálogos de los casos de crear un pedido (D-1008 a D-1015). Pérez:
    LT-01 MAR001 a 9500,00, LT-02 CLV001 a 1200,00, LT-03 PIN001 a 0,00, LT-04
    "Pincel 2 pulgadas" sin vincular a 300,00 y LT-05 TOR009 (dado de baja) a
    800,00. López: LH-9 MAR001 a 9800,00. Aguirre Hnos., activo, sin catálogo;
    Sosa Herramientas, activo, solo con una fila sin vincular; Ferretera Gómez,
    dado de baja, con MAR001.
    """
    martillo = productos["martillo"]
    tornillos = ProductoEmpaquetado.crear(
        nombre="Caja de tornillos 4x30",
        cod_producto="TOR009",
        marca=martillo.marca,
        modelo=martillo.modelo,
        categoria=martillo.categoria,
        tamano=martillo.tamano,
        tipo_medicion="Unidades",
        precio_compra=Decimal("1000.00"),
        es_fraccionable=False,
        es_expirable=False,
        cant_paquete=Decimal("1"),
        cant_reposicion=20,
        cant_stock=Decimal("0"),
        umbral_minimo=5,
    )
    tornillos.dar_baja()
    filas = guardar_catalogo(
        perez,
        [
            ("LT-01", "Martillo carpintero", "MAR001", "9500.00"),
            ("LT-02", "Caja de clavos 2 pulgadas", "CLV001", "1200.00"),
            ("LT-03", "Pintura látex", "PIN001", "0.00"),
            ("LT-04", "Pincel 2 pulgadas", "", "300.00"),
            ("LT-05", "Caja de tornillos 4x30", "TOR009", "800.00"),
        ],
    )
    filas.update(guardar_catalogo(lopez, [("LH-9", "Martillo carpintero", "MAR001", "9800.00")]))
    aguirre = Proveedor.crear("Aguirre Hnos.", "ventas@aguirre.com", "", "")
    sosa = Proveedor.crear("Sosa Herramientas", "ventas@sosa.com", "", "")
    filas.update(guardar_catalogo(sosa, [("S-1", "Pincel 2 pulgadas", "", "300.00")]))
    gomez = Proveedor.crear("Ferretera Gómez", "pedidos@gomez.com", "", "")
    filas.update(guardar_catalogo(gomez, [("G-1", "Martillo carpintero", "MAR001", "9000.00")]))
    gomez.dar_baja()
    return {
        "perez": perez,
        "lopez": lopez,
        "aguirre": aguirre,
        "sosa": sosa,
        "gomez": Proveedor.objects.get(pk=gomez.pk),
        "filas": filas,
        **productos,
    }


@pytest.fixture
def consultas(catalogos, gerente):
    """
    Las consultas de los casos del pedido desde una consulta (D-1030 a D-1035),
    con los catálogos de crear un pedido. CON-00000001, de la gerente,
    Respondida, a Pérez, López y Sosa, con 20 MAR001, 5 CLV001 y 3 PIN001:
    Pérez respondió MAR001 a 1400,00 y PIN001 a 2000,00 (CLV001 no); López,
    MAR001 a 1500,00 y CLV001 a 1300,00 (PIN001 no); Sosa, nada. CON-00000002,
    de la gerente, Finalizada sin pedido, a Pérez, con 20 MAR001 a 1450,00.
    Devuelve lo de los catálogos, las dos consultas y las respuestas.
    """
    from django.core import mail

    from apps.proveedores.models import Consulta
    from apps.proveedores.tests.test_models import consulta_a, responde

    perez, lopez, sosa = catalogos["perez"], catalogos["lopez"], catalogos["sosa"]
    martillo, clavos, pintura = catalogos["martillo"], catalogos["clavos"], catalogos["pintura"]

    primera = consulta_a(
        gerente, [perez, lopez, sosa], [(martillo, 20), (clavos, 5), (pintura, 3)], numero=1
    )
    responde(
        primera, perez, {"MAR001": Decimal("1400.00"), "CLV001": None, "PIN001": Decimal("2000.00")}
    )
    responde(
        primera, lopez, {"MAR001": Decimal("1500.00"), "CLV001": Decimal("1300.00"), "PIN001": None}
    )
    responde(primera, sosa, {"MAR001": None, "CLV001": None, "PIN001": None})
    segunda = consulta_a(gerente, [perez], [(martillo, 20)], numero=2)
    responde(segunda, perez, {"MAR001": Decimal("1450.00")})
    Consulta.objects.filter(pk=primera.pk).update(estado="Respondida")
    Consulta.objects.filter(pk=segunda.pk).update(estado="Finalizada")
    mail.outbox.clear()
    return {
        **catalogos,
        "primera": Consulta.objects.get(pk=primera.pk),
        "segunda": Consulta.objects.get(pk=segunda.pk),
        "respuestas": {
            "perez": primera.respuestas.get(proveedor=perez),
            "lopez": primera.respuestas.get(proveedor=lopez),
            "sosa": primera.respuestas.get(proveedor=sosa),
            "perez_segunda": segunda.respuestas.get(proveedor=perez),
        },
    }
