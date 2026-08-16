"""
Modelos del módulo de Inventario — Gestión Gama.

Por ahora contiene únicamente ProductoEmpaquetado. ProductoFraccionado se
agregará más adelante, junto con la relación entre ambos y la lógica de
fraccionamiento (CU-10). Ese modelo también llevará el campo "estado" con la
misma mecánica que se implementa acá.
"""

from django.db import models


class ProductoEmpaquetado(models.Model):
    """
    Producto que se comercializa como unidad cerrada de compra: una caja de
    tornillos, un martillo, una lata de pintura.

    Es la entidad base del inventario: los productos fraccionados no existen de
    forma independiente, sino que derivan de un empaquetado marcado como
    fraccionable (RF-01, RF-02).

    Requisitos asociados: RF-01 (control de stock), RF-03 (control por falta de
    stock), RF-05 (consulta con filtros), RF-06 (actualización de precios).
    """

    # ---- Opciones de medición ----
    # Define si el producto se cuenta por unidades o se pesa. Es determinante
    # para el cálculo del precio del fraccionado derivado (RF-02): el precio
    # unitario se obtiene dividiendo por la cantidad de unidades o por el peso
    # total del paquete, según corresponda.
    class Medicion(models.TextChoices):
        UNIDADES = "unidades", "Unidades"
        PESO = "peso", "Peso"

    # ---- Estados de stock ----
    # El estado resume la situación del producto respecto de su umbral mínimo.
    # Se almacena como campo y no se calcula al vuelo por dos motivos:
    #
    #   1. Permite filtrar y ordenar por estado directamente en la base de datos
    #      (por ejemplo, listar todos los productos bajo umbral), algo que sería
    #      imposible con una propiedad de Python.
    #   2. El proceso de reposición automática (RF-03, CU-17) necesita detectar
    #      qué productos entraron en estado crítico; tenerlo persistido hace esa
    #      consulta directa y barata.
    class Estado(models.TextChoices):
        SIN_STOCK = "sin_stock", "Sin stock"
        BAJO_STOCK = "bajo_stock", "Stock bajo"
        STOCK_IDEAL = "stock_ideal", "Stock ideal"

    # ---- Identificación ----
    codigo = models.CharField(
        "código de producto",
        max_length=30,
        unique=True,
        help_text="Identificador único del producto dentro del inventario.",
    )
    nombre = models.CharField("nombre", max_length=150)
    marca = models.CharField("marca", max_length=80, blank=True)
    modelo = models.CharField("modelo", max_length=80, blank=True)
    categoria = models.CharField("categoría", max_length=80, blank=True)
    tamano = models.CharField(
        "tamaño",
        max_length=60,
        blank=True,
        help_text="Dimensión o presentación física: 6x40 mm, 500 g, 4 L.",
    )

    # ---- Precios ----
    # Se usa DecimalField y no FloatField porque los flotantes tienen errores de
    # redondeo que, acumulados sobre montos de venta, producen diferencias de
    # caja. Decimal opera con precisión exacta, que es lo que corresponde para
    # valores monetarios.
    precio_compra = models.DecimalField(
        "precio de compra",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Precio al que el proveedor vende el producto.",
    )
    precio_venta = models.DecimalField(
        "precio de venta",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=(
            "Calculado automáticamente a partir del precio de compra y la "
            "fórmula vigente (CU-08). No debe editarse a mano."
        ),
    )

    # ---- Fraccionamiento ----
    es_fraccionable = models.BooleanField(
        "es fraccionable",
        default=False,
        help_text="Indica si el producto puede abrirse para vender sus unidades sueltas.",
    )
    medicion = models.CharField(
        "medición",
        max_length=15,
        choices=Medicion.choices,
        default=Medicion.UNIDADES,
    )
    cantidad_por_paquete = models.DecimalField(
        "unidad / peso por paquete",
        max_digits=10,
        decimal_places=2,
        default=1,
        help_text="Cuántas unidades o cuánto peso contiene un paquete cerrado.",
    )

    # ---- Stock ----
    cantidad_stock = models.PositiveIntegerField(
        "cantidad en stock",
        default=0,
        help_text="Paquetes cerrados disponibles en el almacén.",
    )
    umbral_minimo = models.PositiveIntegerField(
        "umbral mínimo",
        default=30,
        help_text=(
            "Cuando el stock baja de este valor, el producto pasa a estado "
            "'Stock bajo' y el sistema puede disparar la reposición automática "
            "(RF-03). Configurable por producto."
        ),
    )
    estado = models.CharField(
        "estado de stock",
        max_length=15,
        choices=Estado.choices,
        default=Estado.SIN_STOCK,
        editable=False,
        db_index=True,
        help_text=(
            "Calculado automáticamente al guardar, a partir de la cantidad en "
            "stock y el umbral mínimo. No se edita a mano."
        ),
    )

    # ---- Control ----
    # Baja lógica (soft delete): los productos dados de baja conservan sus datos
    # y siguen vinculados a las ventas históricas que los incluyeron. Un borrado
    # físico rompería esos registros y con ellos los informes (R-11 del análisis
    # de riesgos).
    activo = models.BooleanField("activo", default=True)
    creado = models.DateTimeField("fecha de alta", auto_now_add=True)
    modificado = models.DateTimeField("última modificación", auto_now=True)

    class Meta:
        verbose_name = "producto empaquetado"
        verbose_name_plural = "productos empaquetados"
        ordering = ["nombre"]
        indexes = [
            # Índices sobre los campos por los que más se filtra y busca
            # (RF-05). Sin ellos, cada búsqueda recorre la tabla completa.
            models.Index(fields=["codigo"]),
            models.Index(fields=["nombre"]),
            models.Index(fields=["marca"]),
            models.Index(fields=["categoria"]),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.codigo})"

    def save(self, *args, **kwargs):
        """
        Recalcula el estado antes de persistir el producto.

        Se hace acá y no en cada vista o formulario para garantizar que el
        estado nunca quede desactualizado: cualquier cambio en el stock o en el
        umbral, venga de donde venga, lo actualiza automáticamente.

        ADVERTENCIA: las actualizaciones masivas por queryset omiten save() y no
        recalculan el estado. Por ejemplo, esto lo dejaría inconsistente:

            ProductoEmpaquetado.objects.filter(...).update(cantidad_stock=0)

        Al registrar ventas, fraccionamientos o recepciones de pedidos, hay que
        modificar la instancia y llamar a save(), no usar update() sobre el
        queryset.
        """
        self.estado = self.calcular_estado()
        super().save(*args, **kwargs)

    # ------------------------------------------------------------------
    # Cálculo del estado
    # ------------------------------------------------------------------

    def calcular_estado(self):
        """
        Determina el estado de stock según la cantidad disponible.

        Reglas:
            cantidad_stock == 0                 -> Sin stock
            cantidad_stock <= umbral_minimo     -> Stock bajo
            cantidad_stock >  umbral_minimo     -> Stock ideal

        Se expone como método propio y no se resuelve dentro de save() para
        poder verificarlo en los tests sin necesidad de guardar en la base.
        """
        if self.cantidad_stock == 0:
            return self.Estado.SIN_STOCK
        if self.cantidad_stock <= self.umbral_minimo:
            return self.Estado.BAJO_STOCK
        return self.Estado.STOCK_IDEAL

    # ------------------------------------------------------------------
    # Presentación
    # ------------------------------------------------------------------

    @property
    def unidades_por_paquete_texto(self):
        """
        Descripción legible de la cantidad por paquete.

        Devuelve por ejemplo "100 unidades" o "2.50 kg", según la medición.

        Vive en el modelo porque no es una simple comparación: implica elegir
        sufijo según la medición y singularizar el texto cuando la cantidad es
        uno. Resolverlo en el template requeriría varios if anidados repetidos
        en cada pantalla que muestre productos.
        """
        cantidad = self.cantidad_por_paquete
        if self.medicion == self.Medicion.PESO:
            return f"{cantidad} kg"
        # normalize() quita los decimales innecesarios: 100.00 -> 100
        entero = cantidad.normalize()
        sufijo = "unidad" if entero == 1 else "unidades"
        return f"{entero} {sufijo}"
