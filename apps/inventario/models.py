"""
Modelos del módulo de Inventario — Gestión Gama.

Estructura:

    ProductoBase (abstracta)
        |
        +-- ProductoEmpaquetado    unidad cerrada de compra
        +-- ProductoFraccionado    unidades sueltas derivadas de un empaquetado

La clase abstracta agrupa los atributos comunes a ambos tipos. Es abstracta y no
un modelo concreto porque no genera tabla propia: sus campos se copian a cada
subclase, que sí tiene la suya. Esto corresponde a la herencia definida en el
modelo de dominio y evita repetir quince campos en dos lugares, con el riesgo de
que se desincronicen al modificarlos.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models


class ProductoBase(models.Model):
    """
    Atributos y comportamiento comunes a todos los productos del inventario.

    Es una clase abstracta: no crea tabla en la base de datos. Django copia sus
    campos a cada modelo concreto que la herede.
    """

    # ---- Opciones de medición ----
    # Define si el producto se cuenta por unidades o se pesa. Es determinante
    # para el cálculo del precio de compra del fraccionado derivado (RF-02).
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

    # ---- Precio de venta ----
    # Se usa DecimalField y no FloatField porque los flotantes tienen errores de
    # redondeo que, acumulados sobre montos de venta, producen diferencias de
    # caja. Decimal opera con precisión exacta.
    #
    # Cuatro decimales y no dos: el precio de un fraccionado puede ser una
    # fracción muy pequeña del precio del paquete (un gramo de clavos, un
    # tornillo de una caja de 250). Con dos decimales, muchos productos
    # redondearían a cero y perderían todo su valor.
    precio_venta = models.DecimalField(
        "precio de venta",
        max_digits=14,
        decimal_places=4,
        null=True,
        blank=True,
        help_text=(
            "Calculado automáticamente a partir del precio de compra y la "
            "fórmula vigente (CU-08). No debe editarse a mano."
        ),
    )

    medicion = models.CharField(
        "medición",
        max_length=15,
        choices=Medicion.choices,
        default=Medicion.UNIDADES,
    )

    # ---- Stock ----
    cantidad_stock = models.PositiveIntegerField(
        "cantidad en stock",
        default=0,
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
        # abstract = True indica a Django que no cree tabla para esta clase.
        abstract = True
        ordering = ["nombre"]
        indexes = [
            # %(class)s se reemplaza por el nombre de la subclase, de modo que
            # cada modelo concreto obtenga índices con nombres distintos. Sin
            # eso, Django rechazaría los nombres duplicados entre subclases.
            models.Index(fields=["codigo"], name="%(class)s_codigo_idx"),
            models.Index(fields=["nombre"], name="%(class)s_nombre_idx"),
            models.Index(fields=["marca"], name="%(class)s_marca_idx"),
            models.Index(fields=["categoria"], name="%(class)s_categ_idx"),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.codigo})"

    # ------------------------------------------------------------------
    # Cálculo del estado
    # ------------------------------------------------------------------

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


class ProductoEmpaquetado(ProductoBase):
    """
    Producto que se comercializa como unidad cerrada de compra: una caja de
    tornillos, un martillo, una lata de pintura.

    Es la entidad base del inventario: los productos fraccionados no existen de
    forma independiente, sino que derivan de un empaquetado marcado como
    fraccionable (RF-01, RF-02).
    """

    precio_compra = models.DecimalField(
        "precio de compra",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Precio al que el proveedor vende el paquete cerrado.",
    )

    es_fraccionable = models.BooleanField(
        "es fraccionable",
        default=False,
        help_text="Indica si el paquete puede abrirse para vender sus unidades sueltas.",
    )

    cantidad_por_paquete = models.DecimalField(
        "unidad / peso por paquete",
        max_digits=10,
        decimal_places=2,
        default=1,
        help_text=(
            "Cuántas unidades contiene el paquete, o cuántos kilogramos pesa "
            "según la medición configurada."
        ),
    )

    class Meta(ProductoBase.Meta):
        verbose_name = "producto empaquetado"
        verbose_name_plural = "productos empaquetados"

    # ------------------------------------------------------------------
    # Presentación
    # ------------------------------------------------------------------

    # Discriminador de tipo. Permite que el template distinga qué clase de
    # producto está mostrando sin necesidad de inspeccionar el modelo, lo cual
    # importa en la pantalla de inventario, donde ambos tipos se listan juntos.
    es_fraccionado = False
    tipo_display = "Empaquetado"

    @property
    def unidades_por_paquete_texto(self):
        """
        Descripción legible de la cantidad por paquete.

        Devuelve por ejemplo "100 unidades" o "25 kg", según la medición.

        Vive en el modelo porque no es una simple comparación: implica elegir
        sufijo según la medición y singularizar el texto cuando la cantidad es
        uno. Resolverlo en el template requeriría varios if anidados repetidos
        en cada pantalla que muestre productos.
        """
        cantidad = self.cantidad_por_paquete
        if self.medicion == self.Medicion.PESO:
            return f"{cantidad.normalize()} kg"
        # normalize() quita los decimales innecesarios: 100.00 -> 100
        entero = cantidad.normalize()
        sufijo = "unidad" if entero == 1 else "unidades"
        return f"{entero} {sufijo}"


class ProductoFraccionado(ProductoBase):
    """
    Unidades sueltas obtenidas al abrir un producto empaquetado: tornillos de
    una caja, clavos vendidos por peso, metros de cable cortados de un rollo.

    No existe de forma independiente: siempre deriva de un ProductoEmpaquetado
    marcado como fraccionable. De ese origen toma su precio de compra, que no se
    carga a mano sino que se calcula (RF-02).
    """

    paquete_origen = models.OneToOneField(
        ProductoEmpaquetado,
        on_delete=models.PROTECT,
        related_name="producto_fraccionado",
        verbose_name="paquete de origen",
        help_text="Producto empaquetado del cual provienen estas unidades sueltas.",
    )

    class Meta(ProductoBase.Meta):
        verbose_name = "producto fraccionado"
        verbose_name_plural = "productos fraccionados"

    # ------------------------------------------------------------------
    # Presentación
    # ------------------------------------------------------------------

    es_fraccionado = True
    tipo_display = "Fraccionado"

    # ------------------------------------------------------------------
    # Precio de compra derivado
    # ------------------------------------------------------------------

    @property
    def precio_compra(self):
        """
        Costo de una unidad suelta, derivado del paquete de origen (RF-02).

        No se almacena como campo porque es un dato calculado: si se guardara,
        quedaría desactualizado cada vez que cambie el precio del paquete —por
        ejemplo, al procesarse un catálogo de proveedor (CU-11)— y habría que
        acordarse de recalcularlo en cada uno de esos puntos.

        El cálculo es el mismo en ambos casos, porque cantidad_por_paquete ya
        viene expresada en la unidad de venta correspondiente:

            UNIDADES -> precio del paquete / cantidad de unidades que contiene
            PESO     -> precio del paquete / kilogramos que pesa

        Devuelve None si el paquete de origen todavía no tiene precio de compra
        cargado, o si su contenido es cero.
        """
        origen = self.paquete_origen

        if origen.precio_compra is None:
            return None

        cantidad = origen.cantidad_por_paquete

        # Guarda contra división por cero: un paquete mal cargado con cantidad
        # cero rompería el cálculo y, con él, toda la pantalla de inventario.
        if not cantidad:
            return None

        # quantize fija cuatro decimales, coherente con el campo precio_venta.
        return (origen.precio_compra / cantidad).quantize(Decimal("0.0001"))

    @property
    def unidad_texto(self):
        """
        Nombre de la unidad en la que se vende el producto: "unidad" o "kilo".

        Se usa para acompañar el precio en pantalla y dejar claro a qué cantidad
        corresponde el valor mostrado.
        """
        if self.medicion == self.Medicion.PESO:
            return "kilo"
        return "unidad"

    # ------------------------------------------------------------------
    # Validación
    # ------------------------------------------------------------------

    def clean(self):
        """
        Verifica que el paquete de origen sea válido antes de guardar.

        Un producto fraccionado solo puede derivar de un empaquetado marcado
        como fraccionable: si el paquete no está pensado para abrirse (un
        martillo, una llave), no tiene sentido generar unidades sueltas de él.

        clean() lo ejecutan los formularios y el admin de forma automática. Al
        crear instancias por código, hay que llamar a full_clean() de forma
        explícita si se quiere esta validación.
        """
        super().clean()

        if self.paquete_origen_id and not self.paquete_origen.es_fraccionable:
            raise ValidationError(
                {"paquete_origen": ("El paquete de origen debe estar marcado como fraccionable.")}
            )
