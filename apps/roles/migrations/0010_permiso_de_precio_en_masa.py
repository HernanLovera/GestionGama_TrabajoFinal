"""
El permiso de modificar el precio de compra en masa. Lo recibe solo el rol
Gerente, como el de la fórmula de cálculo; el gerente puede dárselo a otro rol.
"""

from django.db import migrations

NOMBRE = "inventario.modificar_precio_en_masa"
DESCRIPCION = (
    "Permite modificar en un porcentaje el precio de compra de los productos que cumplen "
    "los filtros elegidos (lo cual modifica también su precio de venta)."
)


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
        ("roles", "0009_permisos_de_pedidos"),
    ]

    operations = [
        migrations.RunPython(agregar_permiso, quitar_permiso),
    ]
