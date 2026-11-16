"""
El permiso de ver los proveedores. Lo reciben los roles Gerente y Empleado: en
la pantalla de proveedores también están el catálogo, los pendientes y la
consulta de disponibilidad, que son de los dos.
"""

from django.db import migrations

NOMBRE = "proveedores.ver_proveedores"
DESCRIPCION = (
    "Permite ingresar a la lista de proveedores, ver los proveedores y su información, "
    "realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un "
    "proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas "
    "de disponibilidad."
)


def agregar_permiso(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Rol = apps.get_model("roles", "Rol")
    permiso = Permiso.objects.create(nombre=NOMBRE, descripcion=DESCRIPCION)
    for rol in Rol.objects.filter(nombre_rol__in=["Gerente", "Empleado"]):
        rol.permisos.add(permiso)


def quitar_permiso(apps, schema_editor):
    apps.get_model("roles", "Permiso").objects.filter(nombre=NOMBRE).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0004_permiso_de_reactivar_clientes"),
    ]

    operations = [
        migrations.RunPython(agregar_permiso, quitar_permiso),
    ]
