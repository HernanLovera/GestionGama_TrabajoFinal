"""
Fixtures de las pruebas del módulo de Roles — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/Roles/pruebas/PRUEBAS_roles_modelos.md, D-536 a D-549).

La base de prueba tiene los datos que carga la migración: los permisos y los
roles Gerente y Empleado (D-549). Las pruebas con dos conexiones vacían la base
al terminar, así que no dependen de esos datos: crean el rol y el permiso que
usan.
"""

from unittest.mock import patch

import pytest

from apps.roles.models import Permiso, Rol

# Dónde el modelo de roles usa el punto de contacto de usuarios (D-546).
REVOCAR_ROL = "apps.roles.models.revocar_rol"

# Las descripciones de los permisos que usan las pruebas (sección 2.1).
DESCRIPCIONES = {
    "ventas.ver_ventas": (
        "Permite ingresar al registro de ventas (pestaña de ventas y pestaña de reservas), "
        "ver las ventas y su información (detalles de venta o detalles de reserva), y "
        "realizar búsquedas mediante texto o filtros. Además, permite ver el historial de "
        "descuentos."
    ),
    "ventas.registrar_venta": "Permite registrar y cobrar una venta.",
    "ventas.anular_venta": "Permite anular una venta registrada.",
    "inventario.ver_inventario": (
        "Permite ingresar al inventario del sistema, ver los productos y su información, y "
        "realizar búsquedas mediante texto o filtros."
    ),
}


def permiso(nombre):
    """El permiso con ese nombre; lo crea si la base fue vaciada (D-549)."""
    return Permiso.objects.get_or_create(
        nombre=nombre, defaults={"descripcion": DESCRIPCIONES[nombre]}
    )[0]


def permisos(*nombres):
    return [permiso(nombre) for nombre in nombres]


def guardar_rol(nombre, descripcion, baja=False, nombres_permisos=("ventas.registrar_venta",)):
    """Guarda un rol directamente en la base, sin validar, con esos permisos."""
    (rol,) = Rol.objects.bulk_create([Rol(nombre_rol=nombre, descripcion=descripcion, baja=baja)])
    rol.permisos.set(permisos(*nombres_permisos))
    return rol


def nombres_de(rol):
    """Los nombres de los permisos del rol."""
    return set(rol.permisos.values_list("nombre", flat=True))


@pytest.fixture
def cajero(db):
    """El rol activo Cajero, con los permisos de ver y registrar ventas."""
    return Rol.crear(
        "Cajero",
        "Registra y cobra ventas.",
        permisos("ventas.ver_ventas", "ventas.registrar_venta"),
    )


@pytest.fixture
def repositor(db):
    """El rol dado de baja Repositor."""
    return guardar_rol(
        "Repositor",
        "Repone la mercadería.",
        baja=True,
        nombres_permisos=("inventario.ver_inventario",),
    )


@pytest.fixture
def gerente_rol(db):
    """El rol de gerente que carga la migración (id 1)."""
    return Rol.objects.get(pk=1)


@pytest.fixture
def revocar():
    """Reemplaza el punto de contacto de usuarios por un simulador (D-546, D-549)."""
    with patch(REVOCAR_ROL) as simulador:
        yield simulador
