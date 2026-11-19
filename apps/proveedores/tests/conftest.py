"""
Fixtures de las pruebas del módulo de Proveedores — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/Proveedores/pruebas/PRUEBAS_proveedores_modelos.md). Las consultas de
disponibilidad, las respuestas, sus items, los catálogos y los archivos se
guardan directamente en la base: sus operaciones son de otros pasos (D-779).
"""

import hashlib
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
from apps.proveedores.models import Consulta, Proveedor, RespuestaProveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

# Datos válidos del alta (CU-28): nombre, correo, dirección y teléfono.
DATOS_VALIDOS = {
    "nombre": "Distribuidora Pérez S.R.L.",
    "correo": "ventas@perez.com.ar",
    "direccion": "Av. San Martín 1234, Salta",
    "telefono": "3874123456",
}


def en_hora(dia, hora, minuto=0):
    """Fecha y hora de noviembre de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, 11, dia, hora, minuto))


def huella(codigo):
    """La huella SHA-256 de un código de enlace, como la guarda la base (D-784)."""
    return hashlib.sha256(codigo.encode()).hexdigest()


def guardar_proveedor(nombre, correo, direccion="", telefono="", baja=False):
    """Guarda un proveedor directamente en la base, sin validar."""
    return Proveedor.objects.create(
        nombre_proveedor=nombre,
        correo_proveedor=correo,
        direccion_proveedor=direccion,
        telefono_proveedor=telefono,
        baja=baja,
    )


def guardar_consulta(numero, estado, proveedores, respondieron=()):
    """
    Guarda directamente en la base la consulta manual CON-<numero>, creada el
    10/11/2026 a las 9 (vence a las 48 horas), dirigida a esos proveedores. Los
    proveedores de "respondieron" tienen su respuesta como respondida; el resto,
    pendiente.
    """
    consulta = Consulta.objects.create(
        **datos_consulta(
            crear_usuario(roles=Rol.objects.filter(pk=2)), numero=numero, estado=estado
        )
    )
    for proveedor in proveedores:
        respondio = proveedor in respondieron
        RespuestaProveedor.objects.create(
            proveedor=proveedor,
            consulta=consulta,
            precio_total_consulta=Decimal("1500.00") if respondio else None,
            estado="Respondida" if respondio else "Pendiente",
            codigo_enlace=huella(f"CON-{numero}-{proveedor.pk}"),
            enviado=True,
            fecha_hora_respuesta=en_hora(11, 15) if respondio else None,
        )
    return consulta


def datos_consulta(usuario, /, numero=1, **cambios):
    """
    Datos válidos de la consulta manual CON-<numero> del usuario, creada el
    10/11/2026 a las 9 y vencida a las 48 horas, pendiente.
    """
    datos = {
        "cod_consulta": f"CON-{numero:08d}",
        "usuario": usuario,
        "es_automatica": False,
        "fecha_hora_creacion": en_hora(10, 9),
        "fecha_hora_expiracion": en_hora(12, 9),
        "mensaje": "Necesitamos reponer stock.",
        "estado": "Pendiente",
    }
    datos.update(cambios)
    return datos


# Una consulta automática: sin usuario y sin mensaje (D-780, D-781).
AUTOMATICA = {"usuario": None, "es_automatica": True, "mensaje": ""}


def datos_respuesta(proveedor, consulta, /, **cambios):
    """Datos válidos de la respuesta pendiente del proveedor en la consulta, enviada."""
    datos = {
        "proveedor": proveedor,
        "consulta": consulta,
        "precio_total_consulta": None,
        "estado": "Pendiente",
        "codigo_enlace": huella(f"{consulta.cod_consulta}-{proveedor.pk}"),
        "enviado": True,
        "fecha_hora_respuesta": None,
    }
    datos.update(cambios)
    return datos


# Una respuesta ya dada (D-784).
RESPONDIDA = {
    "estado": "Respondida",
    "fecha_hora_respuesta": en_hora(11, 15),
    "precio_total_consulta": Decimal("1500.00"),
}


def datos_item_consulta(respuesta, producto, /, **cambios):
    """Datos válidos de un item sin responder: 20 unidades del producto."""
    datos = {
        "respuesta": respuesta,
        "producto": producto,
        "cant_solicitada": 20,
        "precio_unit": None,
        "precio_total": None,
        "hay_disponible": None,
    }
    datos.update(cambios)
    return datos


# Un item que el proveedor tiene disponible: 20 unidades a 75,00 (D-789).
DISPONIBLE = {
    "hay_disponible": True,
    "precio_unit": Decimal("75.00"),
    "precio_total": Decimal("1500.00"),
}


def datos_item_catalogo(catalogo, /, **cambios):
    """Datos válidos de un item del catálogo: LT-01/b del proveedor, TOR001, a 950,00."""
    datos = {
        "catalogo": catalogo,
        "cod_prod_prov": "LT-01/b",
        "cod_producto": "TOR001",
        "nombre_producto": "Caja de tornillos 6x40",
        "precio_compra": Decimal("950.00"),
    }
    datos.update(cambios)
    return datos


def datos_archivo(proveedor, /, **cambios):
    """Datos válidos de un archivo del catálogo, el más reciente del proveedor."""
    datos = {
        "proveedor": proveedor,
        "archivo": "catalogos/lista_perez.xlsx",
        "nombre_archivo": "lista_perez.xlsx",
        "hash_sha256": huella("contenido de lista_perez.xlsx"),
        "fecha_subida": en_hora(10, 9),
        "mas_reciente": True,
    }
    datos.update(cambios)
    return datos


@pytest.fixture
def perez(db):
    """El proveedor activo "Distribuidora Pérez S.R.L." (ventas@perez.com.ar)."""
    return guardar_proveedor(
        "Distribuidora Pérez S.R.L.",
        "ventas@perez.com.ar",
        "Av. San Martín 1234, Salta",
        "3874123456",
    )


@pytest.fixture
def gomez(db):
    """El proveedor "Ferretera Gómez" (pedidos@gomez.com), dado de baja."""
    return guardar_proveedor("Ferretera Gómez", "pedidos@gomez.com", baja=True)


@pytest.fixture
def lopez(db):
    """El proveedor activo "López Herramientas" (contacto@lopez.com), sin teléfono ni
    dirección."""
    return guardar_proveedor("López Herramientas", "contacto@lopez.com")


@pytest.fixture
def empleado(db):
    """Un usuario activo con el rol Empleado."""
    return crear_usuario(roles=Rol.objects.filter(pk=2))


@pytest.fixture
def consulta(empleado):
    """La consulta manual CON-00000001 del empleado, pendiente."""
    return Consulta.objects.create(**datos_consulta(empleado))


@pytest.fixture
def respuesta(perez, consulta):
    """La respuesta pendiente de Pérez en la consulta CON-00000001."""
    return RespuestaProveedor.objects.create(**datos_respuesta(perez, consulta))


@pytest.fixture
def tornillos(db):
    """El producto empaquetado TOR001 "Caja de tornillos 6x40"."""
    FormulaCalculo.obtener_formula()
    return ProductoEmpaquetado.crear(
        nombre="Caja de tornillos 6x40",
        cod_producto="TOR001",
        marca=Marca.objects.create(nombre="Bahco"),
        modelo=Modelo.objects.create(nombre="B640"),
        categoria=Categoria.objects.create(nombre="Fijaciones"),
        tamano=Tamano.objects.create(nombre="6x40 mm"),
        tipo_medicion="Unidades",
        precio_compra=Decimal("1000.00"),
        es_fraccionable=False,
        es_expirable=False,
        cant_paquete=Decimal("100"),
        cant_reposicion=20,
        cant_stock=Decimal("40"),
        umbral_minimo=10,
    )


@pytest.fixture
def productos_de_los_catalogos(db):
    """
    Los productos de los catálogos de ejemplo (TRES_PRODUCTOS y los que se le
    agregan), activos en el inventario: las filas del catálogo se vinculan por
    el nombre (D-952) y no quedan observaciones que avisar.
    """
    FormulaCalculo.obtener_formula()
    clasificaciones = {
        "marca": Marca.objects.get_or_create(nombre="Bahco")[0],
        "modelo": Modelo.objects.get_or_create(nombre="B640")[0],
        "categoria": Categoria.objects.get_or_create(nombre="Fijaciones")[0],
        "tamano": Tamano.objects.get_or_create(nombre="6x40 mm")[0],
    }
    for codigo, nombre in (
        ("TOR001", "Caja de tornillos 6x40"),
        ("TOR002", "Caja de tornillos 8x60"),
        ("TOR003", "Caja de tornillos 10x80"),
        ("TOR004", "Caja de tornillos 12x100"),
        ("CEM001", "Bolsa de cemento 25 kg"),
    ):
        ProductoEmpaquetado.crear(
            nombre=nombre,
            cod_producto=codigo,
            tipo_medicion="Unidades",
            precio_compra=Decimal("1000.00"),
            es_fraccionable=False,
            es_expirable=False,
            cant_paquete=Decimal("1"),
            **clasificaciones,
        )
