"""
Ayudante de las pruebas de todos los módulos — Gestión Gama (D-579).

Crea usuarios activos y válidos, con todos sus datos obligatorios (D-560) y los
roles indicados, para que cada prueba muestre solo lo que le importa: qué roles
tiene el usuario. No es parte del sistema.
"""

import itertools

from apps.roles.models import Rol
from apps.usuarios.models import Usuario

# Una contraseña que cumple las reglas de D-564.
CONTRASENA = "Ferre#2026"

_numero = itertools.count(1)


def crear_usuario(roles=(), **datos):
    """
    Crea un usuario activo con todos sus datos válidos y esos roles, y lo
    devuelve. Cada llamada usa un DNI y un correo distintos. Cualquier dato se
    puede cambiar pasándolo por nombre (por ejemplo, nombre_usuario="Carlos");
    la contraseña, con password.
    """
    numero = next(_numero)
    contrasena = datos.pop("password", CONTRASENA)
    valores = {
        "nombre_usuario": "Ana",
        "apellido_usuario": "Prueba",
        "dni_usuario": str(40000000 + numero),
        "correo_usuario": f"usuario{numero}@gama.com",
        "telefono_usuario": "3874000000",
        "direccion_usuario": "Calle de Prueba 100, Salta",
        "estado": "Activo",
        "baja": False,
    }
    valores.update(datos)
    usuario = Usuario(**valores)
    usuario.set_password(contrasena)
    usuario.save()
    usuario.roles.set(roles)
    return usuario


def rol_sin_permiso(*nombres):
    """
    Crea y devuelve el rol "Cajero", con todos los permisos del rol Empleado
    menos los indicados: un rol real al que le faltan esos permisos (D-578).
    """
    rol = Rol.objects.create(nombre_rol="Cajero", descripcion="Rol de prueba sin algunos permisos.")
    rol.permisos.set(Rol.objects.get(pk=2).permisos.exclude(nombre__in=nombres))
    return rol
