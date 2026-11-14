"""
Los lotes pasan a ser del producto: se crea el lote de inventario y se copian a
él los lotes de los descuentos por expiración no dados de baja. Los de los
descuentos dados de baja se descartan: quedaron congelados, sin seguir las
ventas, y no coinciden con el stock. La tabla anterior la borra la migración
siguiente de descuentos.
"""

import django.db.models.deletion
from django.db import migrations, models


def pasar_lotes_al_producto(apps, schema_editor):
    """Copia cada lote de un descuento vigente a su producto, con su cantidad y su fecha."""
    LoteDelDescuento = apps.get_model("descuentos", "Lote")
    Lote = apps.get_model("inventario", "Lote")
    Lote.objects.bulk_create(
        Lote(
            producto_id=lote.descuento.producto_id,
            cant_unidades=lote.cant_unidades,
            fecha_expiracion=lote.fecha_expiracion,
        )
        for lote in LoteDelDescuento.objects.filter(descuento__baja=False).select_related(
            "descuento"
        )
    )


class Migration(migrations.Migration):

    dependencies = [
        ("inventario", "0009_contenido_sin_valor_por_defecto"),
        ("descuentos", "0006_dias_de_anticipacion_hasta_4380"),
    ]

    operations = [
        migrations.CreateModel(
            name="Lote",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                (
                    "cant_unidades",
                    models.DecimalField(
                        decimal_places=2, max_digits=8, verbose_name="cantidad de unidades"
                    ),
                ),
                ("fecha_expiracion", models.DateField(verbose_name="fecha de vencimiento")),
                (
                    "producto",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="lotes",
                        to="inventario.producto",
                        verbose_name="producto",
                    ),
                ),
            ],
            options={
                "verbose_name": "Lote",
                "verbose_name_plural": "Lotes",
                "ordering": ["fecha_expiracion", "pk"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("producto", "fecha_expiracion"),
                        name="lote_fecha_unica_por_producto",
                    )
                ],
            },
        ),
        # Volver atrás no devuelve los lotes al descuento: la tabla nueva se borra.
        migrations.RunPython(pasar_lotes_al_producto, migrations.RunPython.noop),
    ]
