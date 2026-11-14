"""
El permiso de cargar lotes pasa a inventario: los lotes son del producto. Es el
mismo permiso, renombrado, así que los roles que lo tenían lo conservan.
"""

from django.db import migrations

VIEJO = (
    "descuentos.cargar_lotes",
    "Permite modificar los lotes de un descuento por expiración (para que el sistema "
    "pida la carga de lotes al aceptar el ingreso de un pedido de mercancía o durante la "
    "creación de un producto, se debe tener este permiso).",
)
NUEVO = (
    "inventario.cargar_lotes",
    "Permite modificar los lotes de un producto expirable (para que el sistema pida la "
    "carga de lotes al fraccionar, al aceptar el ingreso de un pedido de mercancía o "
    "durante la creación de un producto, se debe tener este permiso).",
)


def pasar_a_inventario(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Permiso.objects.filter(nombre=VIEJO[0]).update(nombre=NUEVO[0], descripcion=NUEVO[1])


def volver_a_descuentos(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Permiso.objects.filter(nombre=NUEVO[0]).update(nombre=VIEJO[0], descripcion=VIEJO[1])


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0002_datos_iniciales"),
    ]

    operations = [
        migrations.RunPython(pasar_a_inventario, volver_a_descuentos),
    ]
