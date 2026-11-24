"""
Comando para poblar los roles de ejemplo.

Uso:
    python manage.py poblar_roles

Crea tres roles además de Gerente y Empleado (que crea la migración), con la
misma operación que la pantalla (Rol.crear): Cajero, Repositor y Encargado de
descuentos, cada uno con los permisos de su tarea. No crea usuarios. Se omite
un rol si ya existe uno con ese nombre, para que el comando pueda ejecutarse
varias veces.

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.roles.models import Permiso, Rol


def permisos(*prefijos, menos=(), mas=()):
    """Los permisos que empiezan con esos prefijos, sin los indicados y con los agregados."""
    return [
        permiso
        for permiso in Permiso.objects.order_by("nombre")
        if (permiso.nombre.startswith(prefijos) and permiso.nombre not in menos)
        or permiso.nombre in mas
    ]


class Command(BaseCommand):
    help = "Carga los roles de ejemplo: Cajero, Repositor y Encargado de descuentos."

    @transaction.atomic
    def handle(self, *args, **opciones):
        roles = [
            (
                "Cajero",
                "Registra y cobra ventas, gestiona las reservas y los clientes.",
                permisos("ventas.", "clientes."),
            ),
            (
                "Repositor",
                "Gestiona el inventario: productos, clasificaciones, lotes y fraccionamientos.",
                permisos(
                    "inventario.",
                    menos={"inventario.modificar_formula", "inventario.modificar_precio_en_masa"},
                ),
            ),
            (
                "Encargado de descuentos",
                "Gestiona los descuentos por plazo y por expiración.",
                permisos("descuentos.", mas={"inventario.ver_inventario"}),
            ),
        ]
        creados = 0
        for nombre, descripcion, sus_permisos in roles:
            if Rol.objects.filter(nombre_rol__iexact=nombre).exists():
                continue
            Rol.crear(nombre, descripcion, sus_permisos)
            creados += 1
        self.stdout.write(
            self.style.SUCCESS(f"Se crearon {creados} roles. Total: {Rol.objects.count()} roles.")
        )
