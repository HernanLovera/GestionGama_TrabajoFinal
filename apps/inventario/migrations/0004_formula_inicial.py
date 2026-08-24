"""
Migración de datos: crea la configuración inicial de la fórmula de cálculo.

Se hace como migración y no en el comando de poblado porque la fórmula no es un
dato de prueba: es configuración que el sistema necesita para funcionar. Sin
ella no se puede calcular ningún precio de venta, así que debe existir desde el
momento en que la base se crea, tanto en desarrollo como en producción.

IMPORTANTE: ajustar el número de la dependencia al de la migración anterior
generada por makemigrations, y renombrar el archivo en consecuencia.
"""

from decimal import Decimal

from django.db import migrations

# Valores iniciales acordados con el negocio.
IVA_INICIAL = Decimal("21.00")
GANANCIA_INICIAL = Decimal("103.00")


def crear_formula(apps, schema_editor):
    """
    Crea la fórmula con los valores iniciales.

    Se usa apps.get_model() y no el import directo del modelo: durante una
    migración hay que trabajar con la versión histórica del modelo, tal como
    existía en ese punto del historial, y no con la definición actual del
    código. Importarlo de forma directa rompería la migración en cuanto el
    modelo cambie.
    """
    FormulaCalculo = apps.get_model("inventario", "FormulaCalculo")

    FormulaCalculo.objects.update_or_create(
        pk=1,
        defaults={"iva": IVA_INICIAL, "ganancia": GANANCIA_INICIAL},
    )


def borrar_formula(apps, schema_editor):
    """
    Revierte la migración eliminando la configuración.

    Se define para que la migración sea reversible: sin esta función, Django no
    permitiría deshacerla si hiciera falta volver atrás.
    """
    FormulaCalculo = apps.get_model("inventario", "FormulaCalculo")
    FormulaCalculo.objects.filter(pk=1).delete()


class Migration(migrations.Migration):

    dependencies = [
        # Ajustar al nombre real de la migración anterior.
        ("inventario", "0003_formulacalculo_productofraccionado_precio_compra_and_more"),
    ]

    operations = [
        migrations.RunPython(crear_formula, borrar_formula),
    ]
