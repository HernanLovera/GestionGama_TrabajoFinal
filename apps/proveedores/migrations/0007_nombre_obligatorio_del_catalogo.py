"""
El nombre de cada producto del catálogo pasa a ser obligatorio. Antes de
aplicar la regla, las filas ya guardadas sin nombre quedan como "Sin nombre",
para que la migración no falle.
"""

from django.db import migrations, models
from django.db.models import Q


def poner_sin_nombre(apps, schema_editor):
    """Las filas sin nombre quedan como "Sin nombre"."""
    item = apps.get_model("proveedores", "ItemCatalogoPrecios")
    item.objects.filter(nombre_producto="").update(nombre_producto="Sin nombre")


class Migration(migrations.Migration):

    dependencies = [
        ("proveedores", "0006_codigo_del_proveedor"),
    ]

    operations = [
        migrations.RunPython(poner_sin_nombre, migrations.RunPython.noop),
        # PostgreSQL no deja cambiar una tabla con comprobaciones pendientes de
        # las filas recién cambiadas: se hacen ahora.
        migrations.RunSQL("SET CONSTRAINTS ALL IMMEDIATE", migrations.RunSQL.noop),
        migrations.AlterField(
            model_name="itemcatalogoprecios",
            name="nombre_producto",
            field=models.CharField(
                error_messages={
                    "blank": "El nombre es obligatorio.",
                    "max_length": "El nombre no puede superar los 300 caracteres.",
                },
                max_length=300,
                verbose_name="nombre del producto",
            ),
        ),
        migrations.AddConstraint(
            model_name="itemcatalogoprecios",
            constraint=models.CheckConstraint(
                condition=~Q(nombre_producto=""), name="item_catalogo_nombre_obligatorio"
            ),
        ),
    ]
