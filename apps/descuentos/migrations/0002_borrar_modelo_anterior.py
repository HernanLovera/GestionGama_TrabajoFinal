# Borra el modelo anterior de descuentos (sin datos): lo reemplaza el del modelo
# relacional (0003). Se borra de lo que depende a lo que es dependido.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("descuentos", "0001_initial"),
    ]

    operations = [
        migrations.DeleteModel(name="Lote"),
        migrations.DeleteModel(name="DescuentoExpiracion"),
        migrations.DeleteModel(name="DescuentoPlazo"),
        migrations.DeleteModel(name="Descuento"),
    ]
