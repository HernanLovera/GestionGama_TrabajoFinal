"""
El código del producto del proveedor en el catálogo. Primero vacía las tablas
del módulo (eran datos de prueba) y después cambia el modelo del item del
catálogo.
"""

import django.core.validators
from django.db import migrations, models
from django.db.models import Q


def vaciar(apps, schema_editor):
    # Las claves foráneas se controlan en el momento: si no, los borrados quedan
    # pendientes y PostgreSQL no deja cambiar las tablas en la misma migración.
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute("SET CONSTRAINTS ALL IMMEDIATE")
    for modelo in (
        "ItemConsulta",
        "RespuestaProveedor",
        "Consulta",
        "ItemCatalogoPrecios",
        "ArchivoExcel",
        "CatalogoPrecios",
        "Proveedor",
    ):
        apps.get_model("proveedores", modelo).objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("proveedores", "0005_consulta_erronea_y_cantidad_maxima"),
    ]

    operations = [
        migrations.RunPython(vaciar, migrations.RunPython.noop),
        migrations.RemoveConstraint(
            model_name="itemcatalogoprecios",
            name="item_catalogo_codigo_unico",
        ),
        migrations.AddField(
            model_name="itemcatalogoprecios",
            name="cod_prod_prov",
            field=models.CharField(
                default="", max_length=50, verbose_name="código del producto del proveedor"
            ),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name="itemcatalogoprecios",
            name="cod_producto",
            field=models.CharField(
                blank=True,
                max_length=20,
                validators=[
                    django.core.validators.RegexValidator(
                        message="El código solo puede tener letras mayúsculas y números, sin espacios.",
                        regex="^[A-Z0-9]+$",
                    )
                ],
                verbose_name="código del producto",
            ),
        ),
        migrations.AddConstraint(
            model_name="itemcatalogoprecios",
            constraint=models.UniqueConstraint(
                fields=("catalogo", "cod_prod_prov"), name="item_catalogo_codigo_proveedor_unico"
            ),
        ),
        migrations.AddConstraint(
            model_name="itemcatalogoprecios",
            constraint=models.UniqueConstraint(
                condition=~Q(cod_producto=""),
                fields=("catalogo", "cod_producto"),
                name="item_catalogo_codigo_unico",
            ),
        ),
    ]
