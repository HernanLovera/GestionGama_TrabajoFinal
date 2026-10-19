"""
Renombra las clases de clasificación según el modelo relacional
(Categoria, Marca, Modelo, Tamano). Ver IMPL-006.
"""

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("inventario", "0002_alinear_modelo_relacional"),
    ]

    operations = [
        migrations.RenameModel("CategoriaProducto", "Categoria"),
        migrations.RenameModel("MarcaProducto", "Marca"),
        migrations.RenameModel("ModeloProducto", "Modelo"),
        migrations.RenameModel("TamanoProducto", "Tamano"),
    ]
