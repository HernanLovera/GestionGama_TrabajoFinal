"""
Los lotes pasan a ser del producto (inventario): se borra la tabla de los lotes
del descuento, después de que la migración de inventario los copió.
"""

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("descuentos", "0006_dias_de_anticipacion_hasta_4380"),
        ("inventario", "0010_lote_del_producto"),
    ]

    operations = [
        migrations.DeleteModel(name="Lote"),
    ]
