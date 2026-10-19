"""
Alinea los modelos de inventario con el modelo relacional del proyecto
(docs/modelo_relacional.dbml) y con las decisiones del autor D-01 a D-26
(docs/pruebas/PRUEBAS_inventario_modelos.md).

Se aplica sobre tablas de inventario vacías (D-25): por eso no traspasa datos.
"""

import django.core.validators
import django.db.models.deletion
import django.db.models.functions.text
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("inventario", "0001_initial"),
    ]

    operations = [
        # Nombres de atributos según el MR.
        migrations.RenameField("producto", "codigo", "cod_producto"),
        migrations.RenameField("producto", "cantidad_stock", "cant_stock"),
        migrations.RenameField("productofraccionado", "paquete_origen", "producto_origen"),
        # Baja lógica: activo -> baja.
        migrations.RemoveField(model_name="producto", name="activo"),
        migrations.AddField(
            model_name="producto",
            name="baja",
            field=models.BooleanField(db_index=True, default=False, verbose_name="Dado de baja"),
        ),
        # estado_stock pasa de ProductoEmpaquetado a la clase padre Producto.
        migrations.RemoveField(model_name="productoempaquetado", name="estado_stock"),
        migrations.AddField(
            model_name="producto",
            name="estado_stock",
            field=models.CharField(default="sin_stock", editable=False, max_length=20),
        ),
        migrations.RemoveConstraint(
            model_name="categoriaproducto",
            name="categoria_producto_nombre_unico_sin_distincion_mayusculas",
        ),
        migrations.RemoveConstraint(
            model_name="marcaproducto",
            name="marca_producto_nombre_unico_sin_distincion_mayusculas",
        ),
        migrations.RemoveConstraint(
            model_name="modeloproducto",
            name="modelo_producto_nombre_unico_sin_distincion_mayusculas",
        ),
        migrations.RemoveConstraint(
            model_name="tamanoproducto",
            name="tamano_producto_nombre_unico_sin_distincion_mayusculas",
        ),
        migrations.AddField(
            model_name="categoriaproducto",
            name="baja",
            field=models.BooleanField(db_index=True, default=False, verbose_name="Dado de baja"),
        ),
        migrations.AddField(
            model_name="categoriaproducto",
            name="padre",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="subcategorias",
                to="inventario.categoriaproducto",
                verbose_name="Categoría padre",
            ),
        ),
        migrations.AddField(
            model_name="marcaproducto",
            name="baja",
            field=models.BooleanField(db_index=True, default=False, verbose_name="Dado de baja"),
        ),
        migrations.AddField(
            model_name="modeloproducto",
            name="baja",
            field=models.BooleanField(db_index=True, default=False, verbose_name="Dado de baja"),
        ),
        migrations.AddField(
            model_name="tamanoproducto",
            name="baja",
            field=models.BooleanField(db_index=True, default=False, verbose_name="Dado de baja"),
        ),
        migrations.AlterField(
            model_name="categoriaproducto",
            name="nombre",
            field=models.CharField(max_length=30, verbose_name="nombre"),
        ),
        migrations.AlterField(
            model_name="formulacalculo",
            name="ganancia",
            field=models.PositiveIntegerField(
                default=103,
                help_text="Porcentaje de ganancia que el negocio desea obtener (mayor a 0).",
                validators=[django.core.validators.MinValueValidator(1)],
                verbose_name="ganancia (%)",
            ),
        ),
        migrations.AlterField(
            model_name="formulacalculo",
            name="iva",
            field=models.PositiveIntegerField(
                default=21,
                help_text="Porcentaje de IVA aplicado sobre el precio de compra (entre 1 y 99).",
                validators=[
                    django.core.validators.MinValueValidator(1),
                    django.core.validators.MaxValueValidator(99),
                ],
                verbose_name="IVA (%)",
            ),
        ),
        migrations.AlterField(
            model_name="marcaproducto",
            name="nombre",
            field=models.CharField(max_length=30, verbose_name="nombre"),
        ),
        migrations.AlterField(
            model_name="producto",
            name="cod_producto",
            field=models.CharField(
                help_text="Identificador único y alfanumérico. Es lo que se escanea al vender.",
                max_length=20,
                unique=True,
                validators=[
                    django.core.validators.RegexValidator(
                        message="El código debe ser alfanumérico y no puede contener espacios.",
                        regex="^[A-Za-z0-9]+$",
                    )
                ],
                verbose_name="Código identificador",
            ),
        ),
        migrations.AlterField(
            model_name="producto",
            name="estado_stock",
            field=models.CharField(
                choices=[
                    ("sin_stock", "Sin stock"),
                    ("bajo_stock", "Stock bajo"),
                    ("stock_ideal", "Stock ideal"),
                ],
                default="sin_stock",
                editable=False,
                help_text="Indica si el stock es ideal, bajo o inexistente.",
                max_length=20,
                verbose_name="Estado de stock",
            ),
        ),
        migrations.AlterField(
            model_name="producto",
            name="nombre",
            field=models.CharField(max_length=100, verbose_name="nombre"),
        ),
        migrations.AlterField(
            model_name="producto",
            name="precio_venta",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                editable=False,
                max_digits=10,
                verbose_name="Precio de venta",
            ),
        ),
        migrations.AlterField(
            model_name="producto",
            name="tamano",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="productos",
                to="inventario.tamanoproducto",
                verbose_name="Tamaño",
            ),
        ),
        migrations.AlterField(
            model_name="productoempaquetado",
            name="cant_paquete",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("1"),
                help_text="Cuantas unidades o cuantos kilos contiene cada paquete cerrado.",
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(Decimal("0.01"))],
                verbose_name="Unidades o peso por paquete",
            ),
        ),
        migrations.AlterField(
            model_name="productoempaquetado",
            name="cant_reposicion",
            field=models.PositiveIntegerField(
                default=50,
                help_text="Cantidad que se solicita al proveedor cuando el stock baja del umbral minimo ideal.",
                validators=[django.core.validators.MinValueValidator(1)],
                verbose_name="Cantidad de reposición",
            ),
        ),
        migrations.AlterField(
            model_name="productoempaquetado",
            name="precio_compra",
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                default=Decimal("0.00"),
                help_text="Opcional. Si no se carga, queda en 0 y el precio de venta también.",
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(Decimal("0"))],
                verbose_name="Precio de compra",
            ),
        ),
        migrations.AlterField(
            model_name="productofraccionado",
            name="producto_origen",
            field=models.OneToOneField(
                help_text="Producto empaquetado del cual provienen estas unidades.",
                on_delete=django.db.models.deletion.PROTECT,
                related_name="producto_fraccionado",
                to="inventario.productoempaquetado",
                verbose_name="Producto de origen",
            ),
        ),
        migrations.AddConstraint(
            model_name="categoriaproducto",
            constraint=models.UniqueConstraint(
                django.db.models.functions.text.Lower("nombre"),
                condition=models.Q(("baja", False), ("padre__isnull", True)),
                name="categoria_raiz_nombre_unico_entre_activas",
                violation_error_message="Ya existe una categoría con ese nombre.",
            ),
        ),
        migrations.AddConstraint(
            model_name="categoriaproducto",
            constraint=models.UniqueConstraint(
                django.db.models.functions.text.Lower("nombre"),
                models.F("padre"),
                condition=models.Q(("baja", False)),
                name="categoria_nombre_unico_por_padre_entre_activas",
                violation_error_message="Esa categoría ya tiene una subcategoría con ese nombre.",
            ),
        ),
        migrations.AddConstraint(
            model_name="formulacalculo",
            constraint=models.CheckConstraint(
                condition=models.Q(("iva__gte", 1), ("iva__lte", 99)),
                name="formula_iva_entre_1_y_99",
                violation_error_message="El IVA debe estar entre 1 y 99.",
            ),
        ),
        migrations.AddConstraint(
            model_name="formulacalculo",
            constraint=models.CheckConstraint(
                condition=models.Q(("ganancia__gte", 1)),
                name="formula_ganancia_mayor_a_cero",
                violation_error_message="La ganancia debe ser mayor a 0.",
            ),
        ),
        migrations.AddConstraint(
            model_name="marcaproducto",
            constraint=models.UniqueConstraint(
                django.db.models.functions.text.Lower("nombre"),
                condition=models.Q(("baja", False)),
                name="marca_nombre_unico_entre_activos",
                violation_error_message="Ya existe una marca con ese nombre.",
            ),
        ),
        migrations.AddConstraint(
            model_name="modeloproducto",
            constraint=models.UniqueConstraint(
                django.db.models.functions.text.Lower("nombre"),
                condition=models.Q(("baja", False)),
                name="modelo_nombre_unico_entre_activos",
                violation_error_message="Ya existe un modelo con ese nombre.",
            ),
        ),
        migrations.AddConstraint(
            model_name="producto",
            constraint=models.CheckConstraint(
                condition=models.Q(("cant_stock__gte", 0)),
                name="producto_stock_no_negativo",
                violation_error_message="La cantidad en stock no puede ser negativa.",
            ),
        ),
        migrations.AddConstraint(
            model_name="productoempaquetado",
            constraint=models.CheckConstraint(
                condition=models.Q(("precio_compra__gte", 0)),
                name="empaquetado_precio_compra_no_negativo",
                violation_error_message="El precio de compra no puede ser negativo.",
            ),
        ),
        migrations.AddConstraint(
            model_name="productoempaquetado",
            constraint=models.CheckConstraint(
                condition=models.Q(("cant_paquete__gt", 0)),
                name="empaquetado_cant_paquete_positiva",
                violation_error_message="El contenido del paquete debe ser mayor a 0.",
            ),
        ),
        migrations.AddConstraint(
            model_name="productoempaquetado",
            constraint=models.CheckConstraint(
                condition=models.Q(("cant_reposicion__gte", 1)),
                name="empaquetado_cant_reposicion_positiva",
                violation_error_message="La cantidad de reposición debe ser mayor a 0.",
            ),
        ),
        migrations.AddConstraint(
            model_name="tamanoproducto",
            constraint=models.UniqueConstraint(
                django.db.models.functions.text.Lower("nombre"),
                condition=models.Q(("baja", False)),
                name="tamano_nombre_unico_entre_activos",
                violation_error_message="Ya existe un tamaño con ese nombre.",
            ),
        ),
    ]
