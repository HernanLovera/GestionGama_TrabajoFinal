"""
El permiso de realizar consultas de disponibilidad a los proveedores. Lo
recibe solo el rol Gerente, como los de las operaciones de proveedores.
"""

from django.db import migrations

NOMBRE = "proveedores.realizar_consulta"
DESCRIPCION = "Permite realizar consultas de disponibilidad a los proveedores."


def agregar_permiso(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Rol = apps.get_model("roles", "Rol")
    permiso = Permiso.objects.create(nombre=NOMBRE, descripcion=DESCRIPCION)
    for rol in Rol.objects.filter(nombre_rol="Gerente"):
        rol.permisos.add(permiso)


def quitar_permiso(apps, schema_editor):
    apps.get_model("roles", "Permiso").objects.filter(nombre=NOMBRE).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0007_descripcion_de_ver_proveedores"),
    ]

    operations = [
        migrations.RunPython(agregar_permiso, quitar_permiso),
    ]
