"""
Pruebas del comando que carga los roles de ejemplo para el desarrollo — Gestión
Gama.

Prueba de integración: ejecuta el comando sobre la base de prueba (con los
permisos y los roles de la migración) y verifica los roles que deja.

Fuentes: RF-20, RF-21 y la decisión del autor D-759
(docs/Roles/pruebas/PRUEBAS_roles_modelos.md).
"""

from io import StringIO

import pytest
from django.core.management import call_command

from apps.roles.models import Permiso, Rol


def nombres(*prefijos, menos=()):
    """Los nombres de los permisos que empiezan con esos prefijos, sin los indicados."""
    return {
        p.nombre
        for p in Permiso.objects.all()
        if p.nombre.startswith(prefijos) and p.nombre not in menos
    }


@pytest.mark.django_db
class TestRolesDeEjemplo:
    def test_poblar_roles_carga_tres_roles_de_ejemplo(self):
        """[CP-1376]"""
        call_command("poblar_roles", stdout=StringIO())

        esperados = {
            "Cajero": (
                "Registra y cobra ventas, gestiona las reservas y los clientes.",
                nombres("ventas.", "clientes."),
            ),
            "Repositor": (
                "Gestiona el inventario: productos, clasificaciones, lotes y fraccionamientos.",
                nombres(
                    "inventario.",
                    menos={"inventario.modificar_formula", "inventario.modificar_precio_en_masa"},
                ),
            ),
            "Encargado de descuentos": (
                "Gestiona los descuentos por plazo y por expiración.",
                nombres("descuentos.") | {"inventario.ver_inventario"},
            ),
        }

        def roles():
            return {
                rol.nombre_rol: (
                    rol.descripcion,
                    set(rol.permisos.values_list("nombre", flat=True)),
                    rol.baja,
                    rol.usuarios.count(),
                )
                for rol in Rol.objects.exclude(pk__in=[1, 2])
            }

        assert roles() == {
            nombre: (descripcion, permisos, False, 0)
            for nombre, (descripcion, permisos) in esperados.items()
        }
        assert all(permisos for _, permisos in esperados.values())
        assert Rol.objects.count() == 5

        call_command("poblar_roles", stdout=StringIO())
        assert Rol.objects.count() == 5
        assert roles() == {
            nombre: (descripcion, permisos, False, 0)
            for nombre, (descripcion, permisos) in esperados.items()
        }
