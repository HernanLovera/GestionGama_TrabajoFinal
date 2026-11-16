"""
Los permisos del alta, la modificación y la baja de proveedores. Los recibe
solo el rol Gerente: es el actor de los casos de uso de esas operaciones.
"""

from django.db import migrations

PERMISOS = [
    ("proveedores.alta_proveedor", "Permite registrar un proveedor en el sistema."),
    ("proveedores.modificar_proveedor", "Permite modificar los datos de un proveedor."),
    ("proveedores.baja_proveedor", "Permite dar de baja un proveedor."),
]


def agregar_permisos(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Rol = apps.get_model("roles", "Rol")
    for nombre, descripcion in PERMISOS:
        permiso = Permiso.objects.create(nombre=nombre, descripcion=descripcion)
        for rol in Rol.objects.filter(nombre_rol="Gerente"):
            rol.permisos.add(permiso)


def quitar_permisos(apps, schema_editor):
    nombres = [nombre for nombre, _ in PERMISOS]
    apps.get_model("roles", "Permiso").objects.filter(nombre__in=nombres).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0005_permiso_de_ver_proveedores"),
    ]

    operations = [
        migrations.RunPython(agregar_permisos, quitar_permisos),
    ]
