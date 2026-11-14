"""
Fixtures de las pruebas del módulo de Usuarios — Gestión Gama.

Construidas únicamente a partir de la documentación del proyecto (TF, modelo
relacional y decisiones del autor registradas en
docs/Usuarios/pruebas/PRUEBAS_usuarios_modelos.md, D-559 a D-580). La base de
prueba tiene los permisos y los roles iniciales que carga la migración de roles
(D-539).
"""

import pytest

from apps.roles.models import Permiso, Rol

from .ayudantes import crear_usuario

# Datos válidos del registro (CU-47).
DATOS_VALIDOS = {
    "nombre": "Juan",
    "apellido": "Pérez",
    "dni": "30123456",
    "correo": "juan.perez@gmail.com",
    "telefono": "3874123456",
    "direccion": "Av. Belgrano 1250, Salta",
    "contrasena": "Ferre#2026",
}


def rol_nuevo(nombre, *nombres_permisos, baja=False):
    """Guarda un rol directamente en la base, con esos permisos."""
    (rol,) = Rol.objects.bulk_create(
        [Rol(nombre_rol=nombre, descripcion=f"Rol {nombre}.", baja=baja)]
    )
    rol.permisos.set(Permiso.objects.filter(nombre__in=nombres_permisos))
    return rol


@pytest.fixture
def gerente_rol(db):
    return Rol.objects.get(pk=1)


@pytest.fixture
def empleado_rol(db):
    return Rol.objects.get(pk=2)


@pytest.fixture
def cajero_rol(db):
    """El rol activo Cajero, que solo tiene el permiso de ver las ventas."""
    return rol_nuevo("Cajero", "ventas.ver_ventas")


@pytest.fixture
def repositor_rol(db):
    """El rol dado de baja Repositor."""
    return rol_nuevo("Repositor", "inventario.ver_inventario", baja=True)


@pytest.fixture
def perez(empleado_rol):
    """El usuario activo Pérez, Juan (los datos válidos), con el rol Empleado."""
    return crear_usuario(
        roles=[empleado_rol],
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        dni_usuario="30123456",
        correo_usuario="juan.perez@gmail.com",
        telefono_usuario="3874123456",
        direccion_usuario="Av. Belgrano 1250, Salta",
    )


@pytest.fixture
def lopez(empleado_rol):
    """El usuario pendiente López, María, con el rol Empleado."""
    return crear_usuario(
        roles=[empleado_rol],
        nombre_usuario="María",
        apellido_usuario="López",
        dni_usuario="31555666",
        correo_usuario="maria.lopez@gmail.com",
        estado="Pendiente",
    )


@pytest.fixture
def gomez(empleado_rol):
    """El usuario dado de baja Gómez, Ana."""
    return crear_usuario(
        roles=[empleado_rol],
        nombre_usuario="Ana",
        apellido_usuario="Gómez",
        dni_usuario="28111222",
        correo_usuario="ana.gomez@gmail.com",
        estado="Inactivo",
        baja=True,
    )


@pytest.fixture
def gerente(gerente_rol):
    """El usuario gerente Gómez, Martín, con el rol de gerente."""
    return crear_usuario(
        roles=[gerente_rol],
        nombre_usuario="Martín",
        apellido_usuario="Gómez",
        dni_usuario="25333444",
        correo_usuario="martin.gomez@gmail.com",
    )
