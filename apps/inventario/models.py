from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models, transaction
from django.db.models import Q
from django.db.models.functions import Lower
from django.utils import timezone

# Puntos de contacto con otros módulos.
from apps.descuentos.servicios import (
    actualizar_descuento_expiracion,
    quitar_de_descuentos,
)
from apps.pedidos.servicios import producto_en_pedido_pendiente
from apps.proveedores.servicios import (
    iniciar_reposicion_automatica,
    producto_en_consulta_pendiente,
)
from apps.ventas.servicios import (
    cancelar_reservas_obsoletas,
    cancelar_reservas_vencidas,
    producto_en_cobro_pendiente,
    producto_en_reserva_pendiente,
    unidades_reservadas,
    unidades_reservadas_por_lote,
    vencer_cobros_pendientes,
)

# Precisión de los precios. Se usa Decimal y no float porque los flotantes
# tienen errores de redondeo que, acumulados sobre montos de venta, producen
# diferencias de caja.
CENTAVOS = Decimal("0.01")
CIEN = Decimal("100")
CERO = Decimal("0.00")

# Máximo que admite precio_venta: doce dígitos, dos de ellos decimales.
PRECIO_VENTA_MAXIMO = Decimal("9999999999.99")

# Código identificador: letras mayúsculas y dígitos, sin espacios ni otros
# símbolos. La pantalla convierte a mayúsculas lo que escribe el usuario; acá se
# rechaza cualquier código que no cumpla, venga de donde venga.
validar_codigo = RegexValidator(
    regex=r"^[A-Z0-9]+$",
    message="El código solo puede tener letras mayúsculas y números, sin espacios.",
)


def formatear_decimal(valor):
    """
    Devuelve un Decimal legible, sin ceros sobrantes ni notación científica y
    con coma decimal: 12,5.
    """
    if valor is None:
        return ""

    # Saca los ceros extra que existan en el decimal
    normalizado = valor.normalize()

    # En caso de que un numero entero hubiera quedado como notacion cientifica, lo
    # convierte a decimal normal. Ejemplo: 1E+3 -> 1000
    if normalizado.as_tuple().exponent > 0:
        normalizado = normalizado.quantize(Decimal(1))

    return f"{normalizado}".replace(".", ",")


def es_entero(valor):
    """
    Indica si un número (Decimal, float o int) no tiene parte fraccionaria.

    Función común del modelo: los save() la usan antes de validar,
    porque Django convierte 2,5 en 2 sin avisar en los campos enteros.
    """
    numero = Decimal(str(valor))
    return numero == numero.to_integral_value()


class FormulaCalculo(models.Model):
    """
    Fórmula que determina el precio de venta a partir del de compra.

    precio de venta = precio de compra x (100 + IVA + ganancia) / 100
    """

    iva = models.PositiveIntegerField(
        "IVA (%)",
        default=21,
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        help_text="Porcentaje de IVA aplicado sobre el precio de compra (entre 1 y 99).",
    )
    ganancia = models.PositiveIntegerField(
        "ganancia (%)",
        default=103,
        validators=[MinValueValidator(1)],
        error_messages={"max_value": "La ganancia no puede superar 2.147.483.647."},
        help_text="Porcentaje de ganancia que el negocio desea obtener (mayor a 0).",
    )

    class Meta:
        verbose_name = "Fórmula de cálculo"
        verbose_name_plural = "Fórmula de cálculo"
        constraints = [
            models.CheckConstraint(
                condition=Q(iva__gte=1, iva__lte=99),
                name="formula_iva_entre_1_y_99",
                violation_error_message="El IVA debe estar entre 1 y 99.",
            ),
            models.CheckConstraint(
                condition=Q(ganancia__gte=1),
                name="formula_ganancia_mayor_a_cero",
                violation_error_message="La ganancia debe ser mayor a 0.",
            ),
        ]

    def __str__(self):
        return self.expresion

    def save(self, *args, **kwargs):
        """Valida siempre antes de guardar: un dato inválido nunca llega a la base."""
        # Antes de validar: Django truncaría 10,5 a 10 sin avisar.
        errores = {
            campo: "Debe ser un número entero."
            for campo in ("iva", "ganancia")
            if getattr(self, campo) is not None and not es_entero(getattr(self, campo))
        }
        if errores:
            raise ValidationError(errores)
        self.full_clean()
        super().save(*args, **kwargs)

    @classmethod
    def obtener_formula(cls):
        """
        Devuelve la fórmula de cálculo vigente.

        Existe una sola; si todavía no fue registrada, se crea con los valores
        por defecto: IVA 21 % y ganancia 103 %.
        """
        formula, _ = cls.objects.get_or_create(pk=1)
        return formula

    @property
    def factor(self):
        """
        Crea el multiplicador que convierte un precio de compra en uno de venta.
        Ejemplo: con IVA 21% y ganancia 103%, el factor es (100 + 21 + 103) / 100 = 2,24.
        """
        return (CIEN + self.iva + self.ganancia) / CIEN

    @property
    def expresion(self):
        """
        Representación legible de la fórmula, para mostrar en pantalla. El
        factor va con dos decimales y coma decimal: (100% + 21% + 103%) / 100 = 2,24.
        """
        factor = f"{self.factor:.2f}".replace(".", ",")
        return f"(100% + {self.iva}% + {self.ganancia}%) / 100 = {factor}"

    def aplicar(self, precio_compra):
        """
        Aplica la fórmula a un precio de compra y redondea el resultado a
        centavos con redondeo comercial: la mitad sube.
        """
        return (precio_compra * self.factor).quantize(CENTAVOS, rounding=ROUND_HALF_UP)

    def modificar(self, iva, ganancia):
        """
        Modificación de la fórmula de cálculo. save() valida los parámetros;
        después se recalculan los precios de todos los productos. La contraseña
        del gerente se verifica antes de llamar a este método. Devuelve la
        fórmula. Si algo falla, no queda nada modificado y el objeto vuelve a
        coincidir con la base.
        """
        self.iva, self.ganancia = iva, ganancia
        try:
            with transaction.atomic():
                self.save()
                self.recalcular_precios()
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def recalcular_precios(self):
        """
        Recalcula el precio de venta de los productos empaquetados activos con
        precio de compra; omite los de precio 0 y los dados de baja. Al guardar
        cada paquete se actualiza también su fraccionado. Si con la fórmula
        vigente algún precio superara el máximo, se informa con un error general
        que nombra el producto que sufrió el error.

        Los paquetes quedan bloqueados hasta el final y se leen de la base, en el
        orden de su clave, como en la venta: una venta en curso termina primero y
        el recálculo guarda el stock que dejó; uno que se está dando de baja ya
        no está entre los activos cuando termina la baja, y se omite.
        """
        with transaction.atomic():
            productos = (
                ProductoEmpaquetado.objects.select_for_update()
                .filter(precio_compra__gt=0, baja=False)
                .order_by("pk")
            )
            for producto in productos:
                try:
                    producto.save()
                except ValidationError:
                    raise ValidationError(
                        f"Con esta fórmula, el precio de venta de {producto.cod_producto} "
                        "superaría el máximo permitido."
                    )


class Categoria(models.Model):
    """
    Categoría a la que pertenece un producto.

    Puede tener una categoría padre, formando hasta tres niveles:
    raíz → subcategoría → sub-subcategoría.

    La baja es lógica: una categoría dada de baja sigue referenciada por los
    productos que la usaron, para no perder trazabilidad.
    """

    # Una categoría raíz más dos niveles de subcategorías.
    PROFUNDIDAD_MAXIMA = 3

    nombre = models.CharField("nombre", max_length=30)

    # Destinado para la baja logica.
    baja = models.BooleanField("Dado de baja", default=False, db_index=True)

    padre = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        related_name="subcategorias",
        verbose_name="Categoría padre",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Categoría de producto"
        verbose_name_plural = "Categorías de productos"
        ordering = ["nombre"]
        constraints = [
            # Las categorías raíz no repiten nombre entre sí.
            models.UniqueConstraint(
                Lower("nombre"),
                condition=Q(padre__isnull=True, baja=False),
                name="categoria_raiz_nombre_unico_entre_activas",
                violation_error_message="Ya existe una categoría con ese nombre.",
            ),
            # Las subcategorías de un mismo padre no repiten nombre entre sí.
            models.UniqueConstraint(
                Lower("nombre"),
                "padre",
                condition=Q(baja=False),
                name="categoria_nombre_unico_por_padre_entre_activas",
                violation_error_message="Esa categoría ya tiene una subcategoría con ese nombre.",
            ),
        ]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        """Valida siempre antes de guardar: un dato inválido nunca llega a la base."""
        self.full_clean()
        super().save(*args, **kwargs)

    def validate_constraints(self, exclude=None):
        """
        La unicidad del nombre la controla una restricción de la base.
        Django la informa como error general porque compara el nombre en minúsculas;
        se informa en el campo nombre.
        """
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as error:
            raise ValidationError({"nombre": error.messages}) from error

    def productos_asignados(self):
        """
        Productos empaquetados activos que tienen esta categoría asignada.

        Solo se consultan los empaquetados: la categoría del fraccionado no se
        edita por separado, sino que refleja la de su paquete de origen.
        Un producto dado de baja no cuenta como asignado.
        """
        return ProductoEmpaquetado.objects.filter(categoria=self, baja=False)

    @property
    def nivel(self):
        """Nivel en la jerarquía: 1 para una raíz, 2 para una subcategoría, etc."""
        nivel = 1
        actual = self.padre

        while actual is not None:
            nivel += 1
            actual = actual.padre

        return nivel

    def subcategorias_activas(self):
        """Subcategorías directas que no fueron dadas de baja."""
        return self.subcategorias.filter(baja=False)

    def dar_baja(self):
        """
        Baja lógica de la categoría. Se rechaza si ya está dada de baja, si algún
        producto activo la usa o si tiene subcategorías activas. Los productos y
        subcategorías dados de baja no cuentan.
        """
        if self.baja:
            raise ValidationError("La categoría ya está dada de baja.")

        if self.productos_asignados().exists():
            raise ValidationError(
                "No se puede dar de baja: hay productos activos que usan esta categoría."
            )

        if self.subcategorias_activas().exists():
            raise ValidationError(
                "No se puede dar de baja: la categoría tiene subcategorías activas."
            )

        self.baja = True
        self.save()

    def clean(self):
        """
        Valida la jerarquía: la subcategoría no puede llamarse igual que su
        padre ni superar la profundidad máxima.

        La comparación del nombre con otras categorías raíz o hermanas la
        resuelven las restricciones de unicidad de la base de datos.
        """
        super().clean()

        if self.padre is None:
            return

        if self.nombre and self.nombre.lower() == self.padre.nombre.lower():
            raise ValidationError(
                {"nombre": "Una subcategoría no puede llamarse igual que su categoría padre."}
            )

        if self.padre.nivel >= self.PROFUNDIDAD_MAXIMA:
            raise ValidationError(
                {"padre": "Se alcanzó el máximo de dos niveles de subcategorías."}
            )


class Marca(models.Model):
    """
    Marca a la que pertenece un producto.

    Es una tabla propia y no un texto libre en cada producto: con texto libre,
    "Bosch", "bosch" y "BOSCH" se considerarían marcas distintas.

    La baja es lógica: una marca dada de baja sigue referenciada por los
    productos que la usaron, para no perder trazabilidad.
    """

    nombre = models.CharField("nombre", max_length=30)

    # Destinado para la baja logica.
    baja = models.BooleanField("Dado de baja", default=False, db_index=True)

    class Meta:
        verbose_name = "Marca de producto"
        verbose_name_plural = "Marcas de productos"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(
                Lower("nombre"),
                condition=Q(baja=False),
                name="marca_nombre_unico_entre_activos",
                violation_error_message="Ya existe una marca con ese nombre.",
            ),
        ]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        """Valida siempre antes de guardar: un dato inválido nunca llega a la base."""
        self.full_clean()
        super().save(*args, **kwargs)

    def validate_constraints(self, exclude=None):
        """
        La unicidad del nombre la controla una restricción de la base.
        Django la informa como error general porque compara el nombre en minúsculas;
        se informa en el campo nombre.
        """
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as error:
            raise ValidationError({"nombre": error.messages}) from error

    def productos_asignados(self):
        """
        Productos empaquetados activos que tienen esta marca asignada.

        Solo se consultan los empaquetados: la marca del fraccionado no se
        edita por separado, sino que refleja la de su paquete de origen.
        Un producto dado de baja no cuenta como asignado.
        """
        return ProductoEmpaquetado.objects.filter(marca=self, baja=False)

    def dar_baja(self):
        """
        Baja lógica de la marca. Se rechaza si ya está dada de baja o si
        algún producto activo la usa; los productos dados de baja no cuentan.
        """
        if self.baja:
            raise ValidationError("La marca ya está dada de baja.")

        if self.productos_asignados().exists():
            raise ValidationError(
                "No se puede dar de baja: hay productos activos que usan esta marca."
            )

        self.baja = True
        self.save()


class Tamano(models.Model):
    """
    Tamaño al que pertenece un producto.

    Es una tabla propia y no un texto libre en cada producto: con texto libre,
    "Grande", "grande" y "GRANDE" se considerarían tamaños distintos.

    La baja es lógica: un tamaño dado de baja sigue referenciado por los
    productos que lo usaron, para no perder trazabilidad.
    """

    nombre = models.CharField("nombre", max_length=30)

    # Destinado para la baja logica.
    baja = models.BooleanField("Dado de baja", default=False, db_index=True)

    class Meta:
        verbose_name = "Tamaño de producto"
        verbose_name_plural = "Tamaños de productos"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(
                Lower("nombre"),
                condition=Q(baja=False),
                name="tamano_nombre_unico_entre_activos",
                violation_error_message="Ya existe un tamaño con ese nombre.",
            ),
        ]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        """Valida siempre antes de guardar: un dato inválido nunca llega a la base."""
        self.full_clean()
        super().save(*args, **kwargs)

    def validate_constraints(self, exclude=None):
        """
        La unicidad del nombre la controla una restricción de la base.
        Django la informa como error general porque compara el nombre en minúsculas;
        se informa en el campo nombre.
        """
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as error:
            raise ValidationError({"nombre": error.messages}) from error

    def productos_asignados(self):
        """
        Productos empaquetados activos que tienen este tamaño asignado.

        Solo se consultan los empaquetados: el tamaño del fraccionado no se
        edita por separado, sino que refleja el de su paquete de origen.
        Un producto dado de baja no cuenta como asignado.
        """
        return ProductoEmpaquetado.objects.filter(tamano=self, baja=False)

    def dar_baja(self):
        """
        Baja lógica del tamaño. Se rechaza si ya está dado de baja o si
        algún producto activo lo usa; los productos dados de baja no cuentan.
        """
        if self.baja:
            raise ValidationError("El tamaño ya está dado de baja.")

        if self.productos_asignados().exists():
            raise ValidationError(
                "No se puede dar de baja: hay productos activos que usan este tamaño."
            )

        self.baja = True
        self.save()


class Modelo(models.Model):
    """
    Modelo al que pertenece un producto.

    Es una tabla propia y no un texto libre en cada producto: con texto libre,
    "X100" y "x100" se considerarían modelos distintos.

    La baja es lógica: un modelo dado de baja sigue referenciado por los
    productos que lo usaron, para no perder trazabilidad.
    """

    nombre = models.CharField("nombre", max_length=30)

    # Destinado para la baja logica.
    baja = models.BooleanField("Dado de baja", default=False, db_index=True)

    class Meta:
        verbose_name = "Modelo de producto"
        verbose_name_plural = "Modelos de productos"
        ordering = ["nombre"]
        constraints = [
            models.UniqueConstraint(
                Lower("nombre"),
                condition=Q(baja=False),
                name="modelo_nombre_unico_entre_activos",
                violation_error_message="Ya existe un modelo con ese nombre.",
            ),
        ]

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        """Valida siempre antes de guardar: un dato inválido nunca llega a la base."""
        self.full_clean()
        super().save(*args, **kwargs)

    def validate_constraints(self, exclude=None):
        """
        La unicidad del nombre la controla una restricción de la base.
        Django la informa como error general porque compara el nombre en minúsculas;
        se informa en el campo nombre.
        """
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as error:
            raise ValidationError({"nombre": error.messages}) from error

    def productos_asignados(self):
        """
        Productos empaquetados activos que tienen este modelo asignado.

        Solo se consultan los empaquetados: el modelo del fraccionado no se
        edita por separado, sino que refleja el de su paquete de origen.
        Un producto dado de baja no cuenta como asignado.
        """
        return ProductoEmpaquetado.objects.filter(modelo=self, baja=False)

    def dar_baja(self):
        """
        Baja lógica del modelo. Se rechaza si ya está dado de baja o si
        algún producto activo lo usa; los productos dados de baja no cuentan.
        """
        if self.baja:
            raise ValidationError("El modelo ya está dado de baja.")

        if self.productos_asignados().exists():
            raise ValidationError(
                "No se puede dar de baja: hay productos activos que usan este modelo."
            )

        self.baja = True
        self.save()


class Producto(models.Model):
    """
    Producto del inventario, en su forma común a ambos tipos.

    Permite que las ventas y los descuentos
    apunten a un producto sin importar de qué
    tipo sea, con una sola clave foránea.
    """

    # Los valores guardados son los mismos textos que se muestran en pantalla.
    class TipoMedicion(models.TextChoices):
        UNIDADES = "Unidades", "Unidades"
        PESO = "Peso", "Peso"

    class TipoProducto(models.TextChoices):
        EMPAQUETADO = "Empaquetado", "Empaquetado"
        FRACCIONADO = "Fraccionado", "Fraccionado"

    class EstadoStock(models.TextChoices):
        SIN_STOCK = "Sin stock", "Sin stock"
        STOCK_BAJO = "Stock bajo", "Stock bajo"
        STOCK_IDEAL = "Stock ideal", "Stock ideal"

    cod_producto = models.CharField(
        "Código identificador",
        max_length=20,
        unique=True,
        validators=[validar_codigo],
        help_text="Identificador único y alfanumérico. Es lo que se escanea al vender.",
    )
    nombre = models.CharField("nombre", max_length=100)

    modelo = models.ForeignKey(
        Modelo,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="Modelo",
    )

    marca = models.ForeignKey(
        Marca,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="Marca",
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="Categoría",
    )

    tamano = models.ForeignKey(
        Tamano,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="Tamaño",
    )

    tipo_medicion = models.CharField(
        "Tipo de medición",
        max_length=20,
        choices=TipoMedicion.choices,
        help_text="Indica si el producto se cuenta por unidad o se pesa.",
    )

    es_expirable = models.BooleanField(
        "Es expirable",
        default=False,
        help_text="Indica si el producto puede expirar o no",
    )

    precio_venta = models.DecimalField(
        "Precio de venta",
        max_digits=12,
        decimal_places=2,
        default=CERO,
        editable=False,
    )

    cant_stock = models.DecimalField(
        "Cantidad en stock",
        max_digits=10,
        decimal_places=2,
        default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
        error_messages={
            "max_digits": "El stock no puede superar 99.999.999.",
            "max_whole_digits": "El stock no puede superar 99.999.999.",
        },
    )

    estado_stock = models.CharField(
        "Estado de stock",
        max_length=20,
        choices=EstadoStock.choices,
        default=EstadoStock.SIN_STOCK,
        editable=False,
        help_text="Indica si el stock es ideal, bajo o inexistente.",
    )

    # Destinado para la baja logica.
    baja = models.BooleanField("Dado de baja", default=False, db_index=True)

    tipo_producto = models.CharField(
        "Tipo de producto",
        max_length=20,
        choices=TipoProducto.choices,
        editable=False,
        help_text="Indica si el producto es empaquetado o fraccionado.",
    )

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cant_stock__gte=0),
                name="producto_stock_no_negativo",
                violation_error_message="La cantidad en stock no puede ser negativa.",
            ),
            models.CheckConstraint(
                condition=Q(tipo_medicion__in=["Unidades", "Peso"]),
                name="producto_tipo_medicion_valido",
                violation_error_message="El tipo de medición no es válido.",
            ),
            models.CheckConstraint(
                condition=Q(estado_stock__in=["Sin stock", "Stock bajo", "Stock ideal"]),
                name="producto_estado_stock_valido",
                violation_error_message="El estado de stock no es válido.",
            ),
            models.CheckConstraint(
                condition=Q(tipo_producto__in=["Empaquetado", "Fraccionado"]),
                name="producto_tipo_producto_valido",
                violation_error_message="El tipo de producto no es válido.",
            ),
        ]

    def __str__(self):
        return f"{self.cod_producto} — {self.nombre}"

    @property
    def es_fraccionado(self):
        """
        Indica si este producto es de tipo "Fraccionado".
        """
        return self.tipo_producto == self.TipoProducto.FRACCIONADO

    @property
    def obtener_inst_hija(self):
        """
        Devuelve la instancia de la subclase correspondiente.

        Esta propiedad recupera la instancia completa
        cuando hace falta operar sobre ella.
        """
        if self.es_fraccionado:
            return self.productofraccionado

        return self.productoempaquetado

    @property
    def cant_stock_texto(self):
        """
        Cantidad en stock, formateada según la medición.

        Los productos por unidad se muestran como enteros; los medidos por peso
        conservan sus decimales sin ceros sobrantes.
        """
        if self.tipo_medicion == self.TipoMedicion.PESO:
            return formatear_decimal(self.cant_stock)

        return str(int(self.cant_stock))

    def admite_stock_decimal(self):
        """
        Indica si la cantidad en stock puede tener decimales.

        Cada subclase lo define: un paquete cerrado siempre se cuenta entero.
        """
        return False

    def clean(self):
        """Valida que la cantidad en stock respete la precisión de su tipo."""
        super().clean()

        if (
            self.cant_stock is not None
            and not self.admite_stock_decimal()
            and not es_entero(self.cant_stock)
        ):
            raise ValidationError({"cant_stock": "La cantidad en stock debe ser un número entero."})

    def registrar_en_historial(self):
        """
        Registra en el historial el estado del producto, si cambió alguno de los
        datos que guarda desde su última entrada (o si todavía no tiene, en el
        alta). El stock y la baja no forman parte del estado: cambiarlos no
        agrega entradas, y una modificación sin cambios tampoco.

        Se llama al guardar, dentro de la misma transacción: si el registro
        falla, el cambio del producto no se guarda.
        """
        estado = {
            "tipo_producto": self.tipo_producto,
            "cod_producto": self.cod_producto,
            "nombre": self.nombre,
            "precio_venta": self.precio_venta,
            # Solo el empaquetado tiene precio de compra, umbral y reposición.
            "precio_compra": getattr(self, "precio_compra", None),
            "categoria": self.categoria.nombre,
            "marca": self.marca.nombre,
            "tamano": self.tamano.nombre,
            "modelo": self.modelo.nombre,
            "umbral_minimo": getattr(self, "umbral_minimo", None),
            "cant_reposicion": getattr(self, "cant_reposicion", None),
        }
        if self.historial.values(*estado).last() != estado:
            HistorialProducto.objects.create(producto=self, fecha_hora=timezone.now(), **estado)

    def asignar_tipo_producto(self):
        """
        Determina el tipo de producto según la subclase a la que pertenece.

        Se llama desde el save() de cada subclase, así que no hace falta
        invocarlo al crear un producto: se asigna automáticamente.
        """

        # Dependiendo que tipo de instancia es, asigna un tipo u otro.
        if isinstance(self, ProductoEmpaquetado):
            self.tipo_producto = self.TipoProducto.EMPAQUETADO
        elif isinstance(self, ProductoFraccionado):
            self.tipo_producto = self.TipoProducto.FRACCIONADO
        else:
            raise ValueError("Ocurrio un error al guardar el producto")

    # ------------------------------------------------------------------------
    # Lotes: las unidades de un producto expirable, agrupadas por la fecha en
    # que vencen. Son del producto, tenga o no descuento por expiración; el
    # descuento solo los consulta. Cada operación que cambia los lotes le avisa
    # a descuentos, para que el descuento del producto recalcule su estado.
    # ------------------------------------------------------------------------

    def unidades_por_cargar(self):
        """Las unidades del stock que todavía no están cargadas en lotes."""
        cargadas = sum((lote.cant_unidades for lote in self.lotes.all()), Decimal("0"))
        return self.cant_stock - cargadas

    def cargar_lotes(self, lotes, fecha=None):
        """
        Confirma la carga de lotes: recibe la lista completa que quedó en la
        pantalla, como pares (cantidad, fecha de vencimiento), y deja al producto
        con esos lotes. Solo aplica en un producto expirable. Cada lote
        debe ser válido (también los que no cambian), no puede haber dos con la
        misma fecha y entre todos deben sumar exactamente el stock; si no, quedan
        los lotes anteriores, sin ningún cambio.

        Los lotes se comparan por su fecha, que identifica al lote dentro del
        producto: un lote guardado con la misma fecha y la misma cantidad no se
        toca; con otra cantidad, se actualiza; una fecha guardada que ya no está
        en la lista se elimina, y una fecha nueva crea un lote. Así, un lote que
        no cambia sigue siendo el mismo. Devuelve los lotes como quedaron.

        El producto queda bloqueado hasta el final y su stock se lee de la base:
        si se está registrando una venta del producto, la carga la espera y se
        compara con el stock que dejó; si se está cargando, la venta espera y
        descuenta de los lotes nuevos.
        """
        fecha = fecha or timezone.localdate()
        # Las unidades apartadas por órdenes de Mercado Pago vencidas vuelven antes.
        vencer_cobros_pendientes()
        with transaction.atomic():
            producto = Producto.objects.select_for_update().get(pk=self.pk).obtener_inst_hija
            if not producto.es_expirable:
                raise ValidationError({NON_FIELD_ERRORS: "El producto no es expirable."})
            if producto.baja:
                raise ValidationError({NON_FIELD_ERRORS: "El producto está dado de baja."})

            guardados = {lote.fecha_expiracion: lote for lote in producto.lotes.all()}
            antes = {vence: lote.cant_unidades for vence, lote in guardados.items()}
            nuevos = []
            for cant_unidades, fecha_expiracion in lotes:
                lote = Lote(
                    producto=producto,
                    cant_unidades=cant_unidades,
                    fecha_expiracion=fecha_expiracion,
                )
                lote.validar(producto, fecha)
                nuevos.append(lote)

            fechas = [lote.fecha_expiracion for lote in nuevos]
            if len(set(fechas)) != len(fechas):
                raise ValidationError(
                    {NON_FIELD_ERRORS: "Hay dos lotes con la misma fecha de vencimiento."}
                )

            total = sum((lote.cant_unidades for lote in nuevos), Decimal("0"))
            if total != producto.cant_stock:
                diferencia = "faltan" if total < producto.cant_stock else "sobran"
                raise ValidationError(
                    {
                        NON_FIELD_ERRORS: (
                            f"Los lotes deben sumar las {producto.cant_stock_texto} unidades del "
                            f"producto ({diferencia} unidades por cargar)."
                        )
                    }
                )

            for lote in nuevos:
                guardado = guardados.pop(lote.fecha_expiracion, None)
                if guardado is None:
                    lote.save()
                elif guardado.cant_unidades != lote.cant_unidades:
                    guardado.cant_unidades = lote.cant_unidades
                    guardado.save()
            # Las fechas que quedaron son las que ya no están en la lista.
            for lote in guardados.values():
                lote.delete()
            actualizar_descuento_expiracion(producto, antes, fecha)
            # Un lote reservado puede haber dejado de existir.
            cancelar_reservas_obsoletas(fecha)
        return list(producto.lotes.all())

    def descontar_lotes(self, cantidad, fecha=None):
        """
        Descuenta unidades de los lotes, desde el que vence primero, salteando
        las unidades de cada lote reservadas por las reservas pendientes con
        descuento por expiración (las reservas por plazo no ocupan lotes); si un
        lote no alcanza, sigue con el siguiente, y el que queda sin unidades se
        elimina. Si se pide más de lo que hay sin reservar (hay unidades sin
        cargar), descuenta todo lo que puede y sigue, sin error: el stock ya
        cambió. Devuelve los lotes descontados, como pares (fecha de
        vencimiento, cantidad).

        Los lotes de un producto dado de baja quedan congelados, no se descuenta
        nada.
        """
        if self.baja:
            return []
        pendiente = Decimal(cantidad)
        descontados = []
        reservadas = unidades_reservadas_por_lote(self)
        with transaction.atomic():
            for lote in self.lotes.select_for_update().order_by("fecha_expiracion", "pk"):
                if pendiente <= 0:
                    break
                libres = lote.cant_unidades - reservadas.get(lote.fecha_expiracion, 0)
                if libres <= 0:
                    continue
                tomado = min(libres, pendiente)
                descontados.append((lote.fecha_expiracion, tomado))
                if tomado == lote.cant_unidades:
                    lote.delete()
                else:
                    lote.cant_unidades -= tomado
                    lote.save()
                pendiente -= tomado
            if descontados:
                actualizar_descuento_expiracion(self, None, fecha or timezone.localdate())
        return descontados

    def descontar_del_lote(self, fecha_expiracion, cantidad):
        """
        Descuenta unidades de un lote en particular, el de esa fecha de
        vencimiento (por ejemplo, el de un item de una reserva que se confirma).
        Si el lote queda sin unidades, se elimina. En un producto dado de baja no
        hace nada.
        """
        if self.baja:
            return
        with transaction.atomic():
            lote = self.lotes.select_for_update().get(fecha_expiracion=fecha_expiracion)
            if Decimal(cantidad) >= lote.cant_unidades:
                lote.delete()
            else:
                lote.cant_unidades -= Decimal(cantidad)
                lote.save()
            actualizar_descuento_expiracion(self, None, timezone.localdate())

    def devolver_a_lotes(self, lotes):
        """
        Devuelve a los lotes las unidades que se les descontaron, cuando vuelven
        al stock (por ejemplo, una orden de Mercado Pago que no se aprobó). Recibe
        pares (fecha de vencimiento, cantidad): suma la cantidad al lote de esa
        fecha o, si ya no existe, lo vuelve a crear, aunque la fecha haya pasado
        (lo elimina después la venta siguiente o la tarea diaria). No cambia el
        stock. En un producto no expirable o dado de baja no hace nada.
        """
        if self.baja or not self.es_expirable or not lotes:
            return
        with transaction.atomic():
            for vence, cantidad in lotes:
                lote = self.lotes.filter(fecha_expiracion=vence).first()
                if lote is None:
                    Lote.objects.create(
                        producto=self, cant_unidades=cantidad, fecha_expiracion=vence
                    )
                else:
                    lote.cant_unidades += cantidad
                    lote.save()
            # Sin los lotes de antes: devolver unidades no vuelve a mandar la promoción.
            actualizar_descuento_expiracion(self, None, timezone.localdate())

    def quitar_lotes_vencidos(self, fecha=None):
        """
        Elimina los lotes vencidos y descuenta sus unidades del stock, sin
        volver a descontarlas de los lotes. Un lote vence al terminar el día de
        su fecha, así que se elimina recién al día siguiente.

        Los lotes de un producto dado de baja quedan congelados: no se eliminan
        ni descuentan stock.
        """
        if self.baja:
            return
        fecha = fecha or timezone.localdate()
        vencidos = self.lotes.filter(fecha_expiracion__lt=fecha)
        unidades = sum((lote.cant_unidades for lote in vencidos), Decimal("0"))
        if not unidades:
            return
        with transaction.atomic():
            vencidos.delete()
            producto = self.obtener_inst_hija
            producto.cant_stock -= unidades
            producto.save(ajustar_lotes=False)
            actualizar_descuento_expiracion(producto, None, fecha)
            # Un lote reservado puede haber dejado de existir.
            cancelar_reservas_obsoletas(fecha)


class ProductoEmpaquetado(Producto):
    """
    Producto que se vende en su envase cerrado.

    Es el que se compra al proveedor, así que es el único que tiene precio de
    compra y umbral de reposición. Su stock se cuenta en paquetes enteros,
    aunque el producto se mida por peso.
    """

    precio_compra = models.DecimalField(
        "Precio de compra",
        max_digits=10,
        decimal_places=2,
        default=CERO,
        blank=True,
        validators=[MinValueValidator(Decimal("0"))],
        error_messages={
            "max_digits": "El precio de compra no puede superar 99.999.999,99.",
            "max_whole_digits": "El precio de compra no puede superar 99.999.999,99.",
        },
        help_text="Opcional. Si no se carga, queda en 0 y el precio de venta también.",
    )

    cant_paquete = models.DecimalField(
        "Unidades o peso por paquete",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        error_messages={
            "max_digits": "El contenido por paquete no puede superar 99.999.999,99.",
            "max_whole_digits": "El contenido por paquete no puede superar 99.999.999,99.",
        },
        help_text="Cuantas unidades o cuantos kilos contiene cada paquete cerrado.",
    )

    es_fraccionable = models.BooleanField(
        "Es fraccionable",
        default=False,
        help_text="Indica si el paquete puede abrirse para venderse por unidades sueltas.",
    )

    umbral_minimo = models.PositiveIntegerField(
        "Umbral mínimo",
        default=30,
        error_messages={"max_value": "El umbral mínimo no puede superar 2.147.483.647."},
        help_text=(
            "Cuando el stock baja de este valor, el producto pasa a estado "
            "'Stock bajo' y el sistema puede disparar la reposición automática."
        ),
    )

    cant_reposicion = models.PositiveIntegerField(
        "Cantidad de reposición",
        default=50,
        # Lo que acepta una consulta de disponibilidad por producto: la
        # automática consulta siempre la cantidad de reposición.
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100000, "La cantidad de reposición no puede superar 100.000."),
        ],
        error_messages={"max_value": "La cantidad de reposición no puede superar 100.000."},
        help_text=(
            "Cantidad que se solicita al proveedor cuando el " "stock baja del umbral minimo ideal."
        ),
    )

    class Meta:
        verbose_name = "Producto empaquetado"
        verbose_name_plural = "Productos empaquetados"
        ordering = ["nombre"]
        constraints = [
            models.CheckConstraint(
                condition=Q(precio_compra__gte=0),
                name="empaquetado_precio_compra_no_negativo",
                violation_error_message="El precio de compra no puede ser negativo.",
            ),
            models.CheckConstraint(
                condition=Q(cant_paquete__gt=0),
                name="empaquetado_cant_paquete_positiva",
                violation_error_message="El contenido del paquete debe ser mayor a 0.",
            ),
            models.CheckConstraint(
                condition=Q(cant_reposicion__gte=1),
                name="empaquetado_cant_reposicion_positiva",
                violation_error_message="La cantidad de reposición debe ser mayor a 0.",
            ),
            models.CheckConstraint(
                condition=Q(cant_reposicion__lte=100000),
                name="empaquetado_cant_reposicion_maxima",
                violation_error_message="La cantidad de reposición no puede superar 100.000.",
            ),
        ]

    def save(self, *args, ajustar_lotes=True, **kwargs):
        """
        Calcula el precio de venta, su estado de stock, asigna su tipo
        y propaga los cambios a su fraccionado correspondiente (en caso de poseer uno).

        Al hacerlo en save(), cualquier alta o modificación mantiene ambos
        productos alineados sin que haya que acordarse de hacerlo.

        También revisa si corresponde iniciar la reposición automática y
        ajustar los lotes, sea cual sea el proceso que cambió el stock.
        `ajustar_lotes=False` excluye el ajuste de lotes: lo usa el fraccionamiento,
        que descuenta los lotes aparte.
        """
        stock_anterior = (
            ProductoEmpaquetado.objects.filter(pk=self.pk)
            .values_list("cant_stock", flat=True)
            .first()
            if self.pk
            else None
        )

        # Un precio de compra vacío se guarda como 0, nunca como NULL.
        if self.precio_compra is None:
            self.precio_compra = CERO

        # Antes de validar: Django truncaría 2,5 a 2 sin avisar.
        errores = {
            campo: "Debe ser un número entero."
            for campo in ("umbral_minimo", "cant_reposicion")
            if getattr(self, campo) is not None and not es_entero(getattr(self, campo))
        }
        if errores:
            raise ValidationError(errores)

        self.asignar_tipo_producto()
        self.full_clean()
        self.precio_venta = self.calcular_precio_venta()
        self.estado_stock = self.calcular_estado_stock()
        with transaction.atomic():  # si el ajuste de lotes o el historial fallan, se deshace
            super().save(*args, **kwargs)
            self.propagar_al_fraccionado()
            self.registrar_en_historial()
            # Lotes: las unidades de un expirable siempre cargadas en lotes.
            if ajustar_lotes and self.es_expirable and stock_anterior is not None:
                # Si disminuyó, se descuenta de los lotes. Si aumentó, las unidades
                # nuevas quedan por cargar: la carga la pide la pantalla que
                # provocó el aumento.
                if self.cant_stock < stock_anterior:
                    self.descontar_lotes(stock_anterior - self.cant_stock)
                    # Un lote reservado puede haber dejado de existir.
                    cancelar_reservas_obsoletas()

            # Reposición automática: si el stock disminuyó y quedó bajo el
            # umbral. Se avisa a proveedores cuando la operación queda confirmada;
            # si el aviso falla, la operación no se deshace.
            if (
                not self.baja
                and stock_anterior is not None
                and self.cant_stock < stock_anterior
                and self.cant_stock < self.umbral_minimo
            ):
                transaction.on_commit(lambda: iniciar_reposicion_automatica(self), robust=True)

    @classmethod
    def crear(
        cls,
        *,
        nombre,
        cod_producto,
        marca,
        modelo,
        categoria,
        tamano,
        tipo_medicion,
        cant_paquete,
        es_fraccionable,
        es_expirable,
        precio_compra=None,
        cant_stock=None,
        umbral_minimo=None,
        cant_reposicion=None,
        cod_fraccionable=None,
    ):
        """
        Alta de un producto empaquetado y, si es fraccionable, de su fraccionado.
        Si algo falla, no se registra nada.

        No avisa a descuentos: si el producto es expirable, el descuento por
        expiración lo pide la pantalla del alta, una vez registrado el producto.
        """
        if cod_fraccionable and not es_fraccionable:
            raise ValidationError(
                {
                    "cod_fraccionable": (
                        "Solo se puede cargar un código de fraccionado si el producto es "
                        "fraccionable."
                    )
                }
            )

        # Los opcionales que no se cargan toman su valor por defecto.
        opcionales = {
            "precio_compra": precio_compra,
            "cant_stock": cant_stock,
            "umbral_minimo": umbral_minimo,
            "cant_reposicion": cant_reposicion,
        }
        with transaction.atomic():
            paquete = cls(
                nombre=nombre,
                cod_producto=cod_producto,
                marca=marca,
                modelo=modelo,
                categoria=categoria,
                tamano=tamano,
                tipo_medicion=tipo_medicion,
                cant_paquete=cant_paquete,
                es_fraccionable=es_fraccionable,
                es_expirable=es_expirable,
                **{campo: valor for campo, valor in opcionales.items() if valor is not None},
            )
            paquete.save()  # valida, calcula precio y estado, asigna el tipo

            if es_fraccionable:
                ProductoFraccionado.crear(paquete, cod_fraccionable)

        return paquete

    def modificar(
        self,
        *,
        nombre,
        marca,
        modelo,
        categoria,
        tamano,
        precio_compra,
        cant_reposicion,
    ):
        """
        Modificación del producto empaquetado. Todos los datos son
        obligatorios; el precio de compra puede ser 0. El stock no se modifica
        a mano: solo lo cambian los procesos del sistema. save() valida,
        recalcula precio y estado, y propaga al fraccionado. Si algo falla, no queda
        nada modificado y el objeto vuelve a coincidir con la base.

        Se hace con el producto bloqueado y releído: el stock que se guarda es el
        de la base, aunque una venta u otro proceso lo haya cambiado después de
        leer el producto, y un producto dado de baja mientras tanto no se
        modifica (ni se reactiva).
        """
        # save() convertiría un precio vacío en 0: en la modificación se rechaza antes.
        if precio_compra is None:
            raise ValidationError({"precio_compra": "El precio de compra es obligatorio."})

        try:
            with transaction.atomic():
                list(Producto.objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.baja:
                    raise ValidationError("No se puede modificar: el producto está dado de baja.")
                (
                    self.nombre,
                    self.marca,
                    self.modelo,
                    self.categoria,
                    self.tamano,
                    self.precio_compra,
                    self.cant_reposicion,
                ) = (
                    nombre,
                    marca,
                    modelo,
                    categoria,
                    tamano,
                    precio_compra,
                    cant_reposicion,
                )
                self.save()
        except Exception:  # validación o falla al guardar
            self.refresh_from_db()
            raise

    def aplicar_precio_compra(self, precio_compra, nombre=None):
        """
        Aplica un precio de compra elegido en el gráfico de precios de los
        proveedores: cambia el precio de compra y, al guardar, se recalculan el
        precio de venta del paquete y el de su fraccionado. Con un nombre,
        cambia también el nombre del paquete y el de su fraccionado
        ("<nombre> - a granel"). Devuelve el producto.

        Como la modificación, se hace con el producto bloqueado y releído: un
        producto dado de baja mientras tanto no se modifica. Si algo falla, no
        queda nada modificado y el objeto vuelve a coincidir con la base.
        """
        try:
            with transaction.atomic():
                list(Producto.objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.baja:
                    raise ValidationError("No se puede modificar: el producto está dado de baja.")
                self.precio_compra = precio_compra
                if nombre is not None:
                    self.nombre = nombre
                self.save()
                if nombre is not None and self.es_fraccionable:
                    fraccionado = ProductoFraccionado.objects.get(producto_origen=self)
                    fraccionado.nombre = f"{nombre}{ProductoFraccionado.SUFIJO_NOMBRE}"
                    fraccionado.save()
        except Exception:  # validación o falla al guardar
            self.refresh_from_db()
            raise
        return self

    def modificar_umbral(self, umbral_minimo):
        """
        Modificación del umbral mínimo. save() valida el valor (entero mayor o
        igual a 0, obligatorio) y recalcula el estado de stock. Devuelve el
        producto actualizado, para que la pantalla decida si pregunta por la
        reposición. Si el valor no es válido, no queda nada modificado y el
        objeto vuelve a coincidir con la base.

        Como en la modificación, se hace con el producto bloqueado y releído: el
        estado se calcula con el stock de la base, y un producto dado de baja
        mientras tanto no se modifica.
        """
        try:
            with transaction.atomic():
                list(Producto.objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.baja:
                    raise ValidationError("No se puede modificar: el producto está dado de baja.")
                self.umbral_minimo = umbral_minimo
                self.save()
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def unidades_al_fraccionar(self, cantidad):
        """
        Unidades (o kilos) que se obtienen al fraccionar `cantidad` paquetes.
        Solo para productos fraccionables.
        """
        if not self.es_fraccionable:
            raise ValidationError("El producto no es fraccionable.")
        return cantidad * self.cant_paquete

    def aumentar_stock(self, cantidad):
        """
        Suma paquetes al stock, por ejemplo los de un pedido de mercancía que
        llegó, y devuelve el producto. save() recalcula el estado del stock; en
        un producto que vence no crea lotes: las unidades nuevas quedan por
        cargar, y la carga la pide la pantalla que provocó el aumento.

        Se hace con el producto bloqueado y releído, para sumar sobre el stock
        de la base aunque una venta lo haya cambiado mientras tanto. No controla
        la baja: la usa la llegada de un pedido, y mientras un pedido está
        pendiente sus productos no se pueden dar de baja. Si algo falla, no
        queda nada modificado y el objeto vuelve a coincidir con la base.
        """
        if cantidad is None or cantidad <= 0:
            raise ValidationError({"cant_stock": "La cantidad a aumentar debe ser mayor a 0."})

        try:
            with transaction.atomic():
                list(Producto.objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                self.cant_stock += cantidad
                self.save()
        except Exception:  # validación o falla al guardar
            self.refresh_from_db()
            raise
        return self

    def descontar_stock(self, cantidad):
        """
        Descuenta los paquetes que se fraccionan y devuelve las unidades
        obtenidas. Si la cantidad no es válida, no queda nada modificado.

        Solo se fraccionan los paquetes disponibles: los que están en stock y no
        aparta ninguna reserva pendiente.

        Es parte del fraccionamiento: guarda sin ajustar los lotes, porque el
        fraccionamiento los descuenta aparte. No reutilizar para otras
        disminuciones de stock (por ejemplo, ventas), que sí deben descontar de
        los lotes.
        """
        if not es_entero(cantidad) or cantidad < 1:
            raise ValidationError(
                {"cantidad_a_fraccionar": "La cantidad a fraccionar debe ser al menos 1."}
            )
        if cantidad > self.cant_stock - unidades_reservadas(self):
            raise ValidationError(
                {"cantidad_a_fraccionar": "La cantidad a fraccionar supera el stock disponible."}
            )

        unidades = self.unidades_al_fraccionar(cantidad)
        self.cant_stock -= cantidad
        try:
            with transaction.atomic():
                # Recalcula el estado. Los lotes los descuenta el fraccionamiento.
                self.save(ajustar_lotes=False)
        except ValidationError:
            self.refresh_from_db()
            raise
        return unidades

    def fraccionar(self, cantidad_a_fraccionar):
        """
        Fracciona paquetes: descuenta los paquetes, suma las unidades al
        fraccionado y, si el producto es expirable, descuenta los paquetes de sus
        lotes y arma con ellos la propuesta de lotes del fraccionado (vacía si el
        paquete no tenía lotes cargados; ninguna si no es expirable).
        Devuelve el empaquetado, el fraccionado y la propuesta. Si algo falla, no
        queda nada modificado y los objetos vuelven a coincidir con la base. Un
        producto dado de baja no se fracciona.

        El paquete y su fraccionado quedan bloqueados hasta el final y su stock y
        su baja se leen de la base: si se está registrando una venta de alguno,
        el fraccionamiento la espera y parte del stock que dejó; si se está
        fraccionando, la venta espera. Si otro usuario dio de baja el producto
        después de que se lo leyó, se rechaza: guardarlo con la baja leída antes
        lo volvería a dejar activo.
        """
        # Las unidades apartadas por órdenes de Mercado Pago vencidas y por
        # reservas que pasaron su plazo quedan libres antes.
        vencer_cobros_pendientes()
        cancelar_reservas_vencidas()

        # Referencia tomada antes: refresh_from_db() descarta la relación en memoria.
        fraccionado = getattr(self, "producto_fraccionado", None)
        try:
            with transaction.atomic():
                # En el orden de la clave, como la venta: así nunca se esperan
                # una a la otra.
                productos = [self] + ([fraccionado] if fraccionado is not None else [])
                guardados = {
                    pk: (stock, baja)
                    for pk, stock, baja in Producto.objects.select_for_update()
                    .filter(pk__in=[producto.pk for producto in productos])
                    .order_by("pk")
                    .values_list("pk", "cant_stock", "baja")
                }
                for producto in productos:
                    producto.cant_stock, producto.baja = guardados[producto.pk]
                if self.baja:
                    raise ValidationError("No se puede fraccionar: el producto está dado de baja.")

                unidades = self.descontar_stock(cantidad_a_fraccionar)
                fraccionado.aumentar_stock(unidades)
                propuesta_lotes = None
                if self.es_expirable:
                    descontados = self.descontar_lotes(cantidad_a_fraccionar)
                    # Un lote reservado del paquete puede haber dejado de existir.
                    cancelar_reservas_obsoletas()
                    propuesta_lotes = fraccionado.calcular_propuesta_lotes(
                        descontados, self.cant_paquete
                    )
        except Exception:
            self.refresh_from_db()
            if fraccionado is not None:
                fraccionado.refresh_from_db()
            raise
        return self, fraccionado, propuesta_lotes

    def clean(self):
        """
        Un paquete medido por unidades contiene una cantidad entera, y el precio
        de venta calculado no puede superar el máximo permitido.
        """
        super().clean()

        if (
            self.tipo_medicion == self.TipoMedicion.UNIDADES
            and self.cant_paquete is not None
            and not es_entero(self.cant_paquete)
        ):
            raise ValidationError(
                {"cant_paquete": "Un paquete medido por unidades debe contener un número entero."}
            )

        # Con un precio de compra fuera del tope de la base (que ya informó su
        # error), la cuenta no se hace: con un número muy largo se rompería.
        if (
            self.precio_compra
            and abs(self.precio_compra) < Decimal("100000000")
            and self.calcular_precio_venta() > PRECIO_VENTA_MAXIMO
        ):
            raise ValidationError(
                {
                    "precio_compra": (
                        "Con la fórmula vigente, el precio de venta superaría el máximo "
                        "permitido (9.999.999.999,99)."
                    )
                }
            )

    @property
    def cant_paquete_texto(self):
        """Descripción legible del contenido: "X unidades" o "X kg"."""

        cantidad = formatear_decimal(self.cant_paquete)

        if self.tipo_medicion == self.TipoMedicion.PESO:
            return f"{cantidad} kg"

        sufijo = "unidad" if self.cant_paquete == 1 else "unidades"
        return f"{cantidad} {sufijo}"

    def calcular_precio_venta(self):
        """
        Aplica la fórmula vigente al precio de compra.

        Con precio de compra en 0 el resultado es 0 sin importar la fórmula,
        así que ni siquiera se la consulta.
        """
        if not self.precio_compra:
            return CERO

        formula = FormulaCalculo.obtener_formula()
        return formula.aplicar(self.precio_compra)

    def calcular_estado_stock(self):
        """
        Estado de stock según la cantidad y el umbral mínimo.
        Igual al umbral todavía es "Stock ideal": solo es bajo por debajo.
        """
        if self.cant_stock <= 0:
            return self.EstadoStock.SIN_STOCK
        if self.cant_stock < self.umbral_minimo:
            return self.EstadoStock.STOCK_BAJO
        return self.EstadoStock.STOCK_IDEAL

    def propagar_al_fraccionado(self):
        """
        Actualiza el producto fraccionado derivado (si existe).

        Propaga el precio de venta y los atributos que ambos comparten (los toma
        el fraccionado con sincronizar_con_origen).
        """

        if not hasattr(self, "producto_fraccionado"):
            return

        fraccionado = self.producto_fraccionado
        fraccionado.sincronizar_con_origen()

        campos = list(ProductoFraccionado.CAMPOS_HEREDADOS) + ["precio_venta"]
        super(ProductoFraccionado, fraccionado).save(update_fields=campos)
        fraccionado.registrar_en_historial()

    @classmethod
    def modificar_precio_en_masa(cls, productos, factor):
        """
        Multiplica el precio de compra de los productos por el factor,
        redondeado a centavos (la mitad sube). Al guardar cada uno se recalculan
        su precio de venta y el de su fraccionado, y se registran en sus
        historiales.

        Todo o nada: si el precio de alguno superara el máximo, se informa con
        un error general que lo nombra y no se modifica ninguno. Los productos
        quedan bloqueados hasta el final y se leen de la base, en el orden de su
        clave, como en el recálculo de la fórmula: una venta en curso termina
        primero.
        """
        with transaction.atomic():
            for producto in productos.select_for_update().order_by("pk"):
                try:
                    producto.precio_compra = (producto.precio_compra * factor).quantize(
                        CENTAVOS, rounding=ROUND_HALF_UP
                    )
                    producto.save()
                except (ValidationError, InvalidOperation):
                    # InvalidOperation: un precio tan grande que ni se puede redondear.
                    raise ValidationError(
                        f"Con este porcentaje, el precio de {producto.cod_producto} "
                        "superaría el máximo permitido."
                    )

    def dar_baja(self):
        """
        Baja lógica del producto empaquetado y, si tiene, de su fraccionado.
        Ambos registros se conservan.

        Se rechaza si ya está dado de baja o si el producto participa de
        un pedido, una consulta de disponibilidad, una reserva o un cobro de
        Mercado Pago pendiente, o su fraccionado de una reserva o un cobro
        pendiente.
        Si algún módulo falla, no se da de baja nada.

        El producto y su fraccionado quedan bloqueados antes de controlar: una
        venta o una orden de Mercado Pago que los está usando termina primero, y
        ninguna nueva se cuela entre el control y la baja.
        """
        if self.baja:
            raise ValidationError("El producto ya está dado de baja.")

        fraccionado = getattr(self, "producto_fraccionado", None)
        # Las unidades apartadas por órdenes de Mercado Pago vencidas vuelven antes.
        vencer_cobros_pendientes()

        with transaction.atomic():
            # En el orden de la clave, como la venta. El stock se lee de la base:
            # guardar el leído antes pisaría lo que cambió otra operación.
            productos = [self] + ([fraccionado] if fraccionado else [])
            stock = dict(
                Producto.objects.select_for_update()
                .filter(pk__in=[producto.pk for producto in productos])
                .order_by("pk")
                .values_list("pk", "cant_stock")
            )
            for producto in productos:
                producto.cant_stock = stock[producto.pk]
            if producto_en_pedido_pendiente(self):
                raise ValidationError(
                    "No se puede dar de baja: el producto está en un pedido pendiente."
                )
            if producto_en_consulta_pendiente(self):
                raise ValidationError(
                    "No se puede dar de baja: el producto está en una consulta de "
                    "disponibilidad pendiente."
                )
            if producto_en_reserva_pendiente(self) or (
                fraccionado and producto_en_reserva_pendiente(fraccionado)
            ):
                raise ValidationError(
                    "No se puede dar de baja: el producto está en una reserva pendiente."
                )
            if producto_en_cobro_pendiente(self) or (
                fraccionado and producto_en_cobro_pendiente(fraccionado)
            ):
                raise ValidationError(
                    "No se puede dar de baja: el producto está en un cobro pendiente."
                )

            self.baja = True
            self.save()
            quitar_de_descuentos(self)

            if fraccionado:
                fraccionado.dar_baja()


class ProductoFraccionado(Producto):
    """
    Unidades sueltas obtenidas al abrir un paquete.

    No se compra por separado: nace junto con su paquete de origen y se da de
    baja con él. Su precio deriva del precio de venta del paquete dividido por
    su contenido. No tiene umbral mínimo, así que su estado de stock solo
    puede ser "Sin stock" o "Stock ideal".
    """

    producto_origen = models.OneToOneField(
        ProductoEmpaquetado,
        on_delete=models.PROTECT,
        related_name="producto_fraccionado",
        verbose_name="Producto de origen",
        help_text="Producto empaquetado del cual provienen estas unidades.",
    )

    # Atributos que el fraccionado toma siempre de su paquete de origen.
    #
    # Un tornillo suelto es el mismo producto que los de la caja, así que su
    # marca, categoría, modelo, tamaño, medición y condición de vencimiento no
    # pueden diferir.
    CAMPOS_HEREDADOS = (
        "marca",
        "modelo",
        "categoria",
        "tamano",
        "tipo_medicion",
        "es_expirable",
    )

    # Sufijo que se agrega al nombre del paquete para formar el del fraccionado
    # como nombre por defecto.
    # Ejemplo: "Caja de tornillos" -> "Caja de tornillos - a granel"
    SUFIJO_NOMBRE = " - a granel"

    class Meta:
        verbose_name = "Producto fraccionado"
        verbose_name_plural = "Productos fraccionados"
        ordering = ["nombre"]

    def save(self, *args, ajustar_lotes=True, **kwargs):
        """
        Sincroniza con el paquete, asigna su tipo de producto, calcula el
        precio y el estado de stock antes de guardar.

        También ajusta los lotes del producto.
        `ajustar_lotes=False` lo excluye: lo usa el fraccionamiento, que maneja
        los lotes aparte.
        """
        stock_anterior = (
            ProductoFraccionado.objects.filter(pk=self.pk)
            .values_list("cant_stock", flat=True)
            .first()
            if self.pk
            else None
        )

        self.asignar_tipo_producto()
        self.sincronizar_con_origen()  # datos heredados y precio de venta
        self.full_clean()
        self.estado_stock = self.calcular_estado_stock()
        with transaction.atomic():  # si el ajuste de lotes o el historial fallan, se deshace
            super().save(*args, **kwargs)
            self.registrar_en_historial()
            # Lotes: las unidades de un expirable siempre cargadas en lotes.
            if ajustar_lotes and self.es_expirable and stock_anterior is not None:
                # Si disminuyó, se descuenta de los lotes. Si aumentó, las unidades
                # nuevas quedan por cargar: la carga la pide la pantalla que
                # provocó el aumento.
                if self.cant_stock < stock_anterior:
                    self.descontar_lotes(stock_anterior - self.cant_stock)
                    # Un lote reservado puede haber dejado de existir.
                    cancelar_reservas_obsoletas()

    @classmethod
    def crear(cls, paquete, cod_producto):
        """
        Alta del fraccionado de un paquete fraccionable.

        Nombre "<paquete> - a granel" y stock 0; el resto se hereda al guardar.
        Los errores de su código se informan en "cod_fraccionable", el dato que
        cargó el usuario en el alta del paquete.
        """
        fraccionado = cls(
            producto_origen=paquete,
            cod_producto=cod_producto,
            nombre=f"{paquete.nombre}{cls.SUFIJO_NOMBRE}",
            cant_stock=Decimal("0"),
        )
        try:
            fraccionado.save()
        except ValidationError as error:
            errores = error.message_dict
            if "cod_producto" in errores:
                errores["cod_fraccionable"] = errores.pop("cod_producto")
            raise ValidationError(errores) from error
        return fraccionado

    def modificar(self, nombre):
        """
        Modificación del producto fraccionado: solo el nombre, obligatorio (el
        stock lo cambian los procesos del sistema). Si no es válido, no queda
        nada modificado y el objeto vuelve a coincidir con la base.

        Como la del empaquetado, se hace con el producto bloqueado y releído: se
        guarda el stock de la base, y uno dado de baja mientras tanto no se
        modifica.
        """
        try:
            with transaction.atomic():
                list(Producto.objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.baja:
                    raise ValidationError("No se puede modificar: el producto está dado de baja.")
                self.nombre = nombre
                self.save()
        except Exception:  # validación o falla al guardar
            self.refresh_from_db()
            raise

    def aumentar_stock(self, cantidad):
        """
        Suma unidades (o kilos) al stock del fraccionado. save() valida la
        precisión según la medición y recalcula el estado. Devuelve el producto.
        Si la cantidad no es válida, no queda nada modificado y el objeto vuelve
        a coincidir con la base.

        Es parte del fraccionamiento: guarda sin ajustar los lotes, porque las
        unidades nuevas se cargan con la propuesta del fraccionamiento. No
        reutilizar para otros aumentos de stock, que sí deben pedir la carga de
        lotes.
        """
        if cantidad is None or cantidad <= 0:
            raise ValidationError({"cant_stock": "La cantidad a aumentar debe ser mayor a 0."})

        self.cant_stock += cantidad
        try:
            # Las unidades nuevas se cargan con la propuesta del fraccionamiento.
            self.save(ajustar_lotes=False)
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def calcular_propuesta_lotes(self, lotes_descontados, cant_paquete):
        """
        Propuesta de lotes para el fraccionado: un lote por cada lote descontado
        del paquete, con su fecha y la cantidad de paquetes por el contenido de
        cada paquete. No se guarda.
        """
        propuesta = []
        for vence, paquetes in lotes_descontados:
            # Los dos valores llegan de la base con dos decimales y el producto
            # tendría cuatro (500.0000); un lote admite dos, como el stock.
            cantidad = (paquetes * cant_paquete).quantize(Decimal("0.01"))
            propuesta.append((vence, cantidad))
        return propuesta

    def admite_stock_decimal(self):
        """Las unidades sueltas por peso se cuentan en kilos con hasta dos decimales."""
        return self.tipo_medicion == self.TipoMedicion.PESO

    def calcular_estado_stock(self):
        """Sin umbral mínimo: "Sin stock" o "Stock ideal"."""
        if self.cant_stock <= 0:
            return self.EstadoStock.SIN_STOCK
        return self.EstadoStock.STOCK_IDEAL

    def sincronizar_con_origen(self):
        """
        Toma de su paquete de origen los datos que hereda y recalcula su precio de
        venta a partir del de su paquete. No guarda: lo hace quien lo llama.
        """
        for campo in self.CAMPOS_HEREDADOS:
            setattr(self, campo, getattr(self.producto_origen, campo))
        self.precio_venta = self.calcular_precio_venta()

    def dividir_por_contenido(self, monto):
        """
        Divide el monto de un paquete por su contenido.
        """

        if monto is None:
            return None

        contenido = self.producto_origen.cant_paquete

        if not contenido:
            return None

        # Redondeo comercial: la mitad sube.
        return (monto / contenido).quantize(CENTAVOS, rounding=ROUND_HALF_UP)

    def calcular_precio_venta(self):
        """
        Precio de venta de una unidad suelta.

        Se deriva del precio de VENTA del paquete y no de aplicar la fórmula
        sobre el precio de compra unitario. Matemáticamente ambos caminos dan el
        mismo resultado, pero derivarlo del paquete garantiza que los dos
        precios nunca puedan discrepar por diferencias de redondeo.
        """

        return self.dividir_por_contenido(self.producto_origen.precio_venta) or CERO

    def clean(self):
        """
        Verifica que el paquete de origen sea válido y la precisión del stock.

        Un fraccionado solo puede derivar de un empaquetado marcado como
        fraccionable: si el paquete no está pensado para abrirse, no tiene
        sentido generar unidades sueltas de él.
        """
        if self.producto_origen_id and not self.producto_origen.es_fraccionable:
            raise ValidationError(
                {"producto_origen": ("El paquete de origen debe estar marcado como fraccionable.")}
            )

        # La medición se hereda del paquete: se sincroniza antes de validar el
        # stock, para no depender de que el fraccionado ya se haya guardado.
        if self.producto_origen_id:
            self.sincronizar_con_origen()

        super().clean()

    def dar_baja(self):
        """
        Baja lógica del fraccionado. Solo se hace junto con la de su
        paquete de origen: si el paquete sigue activo, se rechaza.
        """
        if self.baja:
            raise ValidationError("El producto ya está dado de baja.")

        if not self.producto_origen.baja:
            raise ValidationError(
                "El producto fraccionado solo se da de baja junto con su paquete de origen."
            )

        self.baja = True
        self.save()
        quitar_de_descuentos(self)


class Lote(models.Model):
    """Unidades de un producto expirable que vencen el mismo día."""

    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="lotes",
        verbose_name="producto",
    )
    cant_unidades = models.DecimalField("cantidad de unidades", max_digits=8, decimal_places=2)
    fecha_expiracion = models.DateField("fecha de vencimiento")

    class Meta:
        verbose_name = "Lote"
        verbose_name_plural = "Lotes"
        ordering = ["fecha_expiracion", "pk"]
        constraints = [
            # La fecha identifica al lote dentro de su producto.
            models.UniqueConstraint(
                fields=["producto", "fecha_expiracion"],
                name="lote_fecha_unica_por_producto",
            ),
        ]

    def __str__(self):
        return f"{self.cant_unidades} unidades, vencen el {self.fecha_expiracion:%d/%m/%Y}"

    def validar(self, producto, fecha):
        """
        La cantidad debe ser mayor a 0 y entera, salvo en un producto que admite
        stock con decimales (fraccionado por peso, hasta dos); la fecha de
        vencimiento, como mínimo la fecha indicada (un lote puede vencer hoy).
        """
        errores = {}
        if self.cant_unidades is not None:
            if self.cant_unidades <= 0:
                errores["cant_unidades"] = "La cantidad debe ser mayor a 0."
            elif not producto.admite_stock_decimal() and not es_entero(self.cant_unidades):
                errores["cant_unidades"] = "La cantidad debe ser un número entero."
        if self.fecha_expiracion is not None and self.fecha_expiracion < fecha:
            errores["fecha_expiracion"] = "La fecha de vencimiento no puede ser anterior a hoy."
        try:
            self.full_clean(exclude=["producto"])
        except ValidationError as error:
            for campo, mensajes in error.message_dict.items():
                errores.setdefault(campo, mensajes[0])
        if errores:
            raise ValidationError(errores)


class HistorialProducto(models.Model):
    """
    Una entrada del historial de cambios de un producto: su estado después del
    alta o de un cambio en sus datos, con la fecha y la hora.

    Las clasificaciones se guardan por su nombre y no como referencia: si
    después se renombra una, la entrada conserva el nombre que tenía. El
    precio de compra, el umbral y la reposición solo los tiene el empaquetado;
    en un fraccionado quedan vacíos.
    """

    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="historial",
        verbose_name="producto",
    )
    tipo_producto = models.CharField(
        "tipo de producto", max_length=20, choices=Producto.TipoProducto.choices
    )
    cod_producto = models.CharField("código", max_length=20)
    nombre = models.CharField("nombre", max_length=100)
    precio_venta = models.DecimalField("precio de venta", max_digits=12, decimal_places=2)
    precio_compra = models.DecimalField(
        "precio de compra", max_digits=10, decimal_places=2, null=True, blank=True
    )
    categoria = models.CharField("categoría", max_length=30)
    marca = models.CharField("marca", max_length=30)
    tamano = models.CharField("tamaño", max_length=30)
    modelo = models.CharField("modelo", max_length=30)
    fecha_hora = models.DateTimeField("fecha y hora")
    umbral_minimo = models.PositiveIntegerField("umbral mínimo", null=True, blank=True)
    cant_reposicion = models.PositiveIntegerField("cantidad de reposición", null=True, blank=True)

    class Meta:
        verbose_name = "entrada del historial de producto"
        verbose_name_plural = "historial de productos"
        ordering = ["fecha_hora", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_producto__in=Producto.TipoProducto.values),
                name="historialproducto_tipo_producto_valido",
                violation_error_message="El tipo de producto no es válido.",
            ),
        ]

    def __str__(self):
        return f"{self.cod_producto} ({self.fecha_hora:%d/%m/%Y %H:%M})"
