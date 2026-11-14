"""
El permiso de reactivar clientes. Lo reciben los roles que pueden dar de baja
clientes, para que quien da de baja pueda deshacerlo.
"""

from django.db import migrations

NOMBRE = "clientes.reactivar_cliente"
DESCRIPCION = "Permite reactivar un cliente dado de baja."


def agregar_permiso(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Rol = apps.get_model("roles", "Rol")
    permiso = Permiso.objects.create(nombre=NOMBRE, descripcion=DESCRIPCION)
    for rol in Rol.objects.filter(permisos__nombre="clientes.baja_cliente"):
        rol.permisos.add(permiso)


def quitar_permiso(apps, schema_editor):
    apps.get_model("roles", "Permiso").objects.filter(nombre=NOMBRE).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0003_permiso_de_cargar_lotes"),
    ]

    operations = [
        migrations.RunPython(agregar_permiso, quitar_permiso),
    ]
