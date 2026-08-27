"""
Modelos del módulo de Inventario — Gestión Gama.

Estructura:

    FormulaCalculo             configuración única del cálculo de precios
    ProductoBase (abstracta)
        |
        +-- ProductoEmpaquetado    unidad cerrada de compra
        +-- ProductoFraccionado    unidades sueltas derivadas de un empaquetado

La clase abstracta agrupa los atributos comunes a ambos tipos. Es abstracta y no
un modelo concreto porque no genera tabla propia: sus campos se copian a cada
subclase, que sí tiene la suya. Esto corresponde a la herencia definida en el
modelo de dominio y evita repetir campos en dos lugares, con el riesgo de que se
desincronicen al modificarlos.
"""

from datetime import timedelta  # noqa
from decimal import Decimal

from django.conf import settings  # noqa
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone  # noqa

# Precisión de los precios. Se usa Decimal y no float porque los flotantes
# tienen errores de redondeo que, acumulados sobre montos de venta, producen
# diferencias de caja.
CENTAVOS = Decimal("0.01")
CIEN = Decimal("100")
RECALCULO_VENCE_EN = timedelta(minutes=10)
# Precisión del stock fraccionado por peso: tres decimales permiten registrar
# hasta el gramo (0.001 kg), que es la unidad más chica que una báscula de
# ferretería distingue.
GRAMO = Decimal("0.001")


def formatear_decimal(valor):
    """
    Devuelve un Decimal legible, sin ceros sobrantes ni notación científica.

    normalize() quita los decimales innecesarios (100.50 -> 100.5), pero también
    los ceros enteros, y compensa con un exponente: 100.00 se convierte en 1E+2.
    Ese formato es correcto para un cálculo y desconcertante en pantalla.

    Cuando el exponente resulta positivo —la señal de que ocurrió esa
    conversión— se revierte con quantize. El formato "f" del final garantiza que
    la representación nunca use notación científica.
    """
    if valor is None:
        return ""

    normalizado = valor.normalize()

    if normalizado.as_tuple().exponent > 0:
        normalizado = normalizado.quantize(Decimal(1))

    return f"{normalizado:f}"


class FormulaCalculo(models.Model):
    """
    Configuración del cálculo del precio de venta (RF-06, CU-08, CU-09).

    El precio de venta se obtiene multiplicando el precio de compra por un
    factor que surge de dos porcentajes:

        factor = (100 + IVA + ganancia) / 100

    Por ejemplo, con IVA 21% y ganancia 103%:

        factor = (100 + 21 + 103) / 100 = 2.24
        precio de venta = 2.24 x precio de compra

    Se modela como SINGLETON: existe una sola instancia en todo el sistema, con
    pk fija en 1. La alternativa —guardar los porcentajes en settings.py— fue
    descartada porque el gerente debe poder modificarlos desde la interfaz sin
    tocar código ni reiniciar el servidor (CU-09).
    """

    # pk fija: garantiza que nunca existan dos configuraciones distintas
    # compitiendo entre sí.
    PK = 1

    iva = models.PositiveIntegerField(
        "IVA (%)",
        default=21,
        help_text="Porcentaje de IVA aplicado sobre el precio de compra.",
    )
    ganancia = models.PositiveIntegerField(
        "ganancia (%)",
        default=103,
        help_text="Porcentaje de ganancia que el negocio desea obtener.",
    )
    # ---- Control de recálculo en curso ----
    # Mientras la fórmula se está aplicando, ningún otro usuario debe poder
    # operar sobre productos: una venta registrada a mitad del proceso tomaría
    # el precio viejo de unos productos y el nuevo de otros.
    recalculo_en_curso = models.BooleanField(
        "recálculo en curso",
        default=False,
        editable=False,
    )
    recalculo_iniciado = models.DateTimeField(
        "inicio del recálculo",
        null=True,
        blank=True,
        editable=False,
    )
    recalculo_usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
        verbose_name="usuario que ejecuta el recálculo",
        help_text=(
            "Se excluye del bloqueo: es quien está esperando el resultado del "
            "proceso y debe poder ver su avance."
        ),
    )

    modificado = models.DateTimeField("última modificación", auto_now=True)

    class Meta:
        verbose_name = "fórmula de cálculo"
        verbose_name_plural = "fórmula de cálculo"

    def __str__(self):
        return f"IVA {self.iva}% + ganancia {self.ganancia}% (factor {self.factor})"

    def save(self, *args, **kwargs):
        """
        Fuerza la pk a 1 antes de guardar.

        Es lo que hace efectivo el patrón singleton: cualquier intento de crear
        una segunda configuración sobreescribe la existente en lugar de generar
        un registro nuevo.
        """
        self.pk = self.PK
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """
        Impide borrar la configuración.

        Sin fórmula, el sistema no puede calcular ningún precio de venta. Se
        bloquea el borrado en lugar de manejar el caso en cada punto de uso.
        """
        raise ValidationError("La fórmula de cálculo no puede eliminarse.")

    @classmethod
    def obtener(cls):
        """
        Devuelve la configuración vigente, creándola con los valores iniciales
        si todavía no existe.

        Se usa este método en lugar de consultar el modelo directamente para que
        ningún punto del sistema tenga que preocuparse por el caso de que la
        fórmula no esté cargada.
        """
        formula, _ = cls.objects.get_or_create(pk=cls.PK)
        return formula

    @property
    def factor(self):
        """
        Multiplicador que convierte un precio de compra en precio de venta.

        Se redondea a dos decimales, que es la precisión con la que se define
        comercialmente el margen: un factor de 2.24 se lee directamente como
        "124% por encima del costo".
        """
        return ((CIEN + self.iva + self.ganancia) / CIEN).quantize(CENTAVOS)

    @property
    def expresion(self):
        """
        Representación legible de la fórmula, para mostrar en pantalla.

        Devuelve por ejemplo: "(100% + 21% + 103%) / 100 = 2.24"
        """
        return f"(100% + {self.iva}% + {self.ganancia}%) / 100 = {self.factor}"

    def calcular_precio_venta(self, precio_compra):
        """
        Aplica la fórmula a un precio de compra.

        Devuelve None si el precio de compra no está definido, de modo que quien
        llame no tenga que verificarlo por su cuenta.
        """
        if precio_compra is None:
            return None
        return (precio_compra * self.factor).quantize(CENTAVOS)

    def recalcular_todos_los_precios(self):
        """
        Recalcula los precios de venta de todo el inventario (CU-09).

        Es la operación que dispara la modificación de la fórmula. Recorre los
        productos empaquetados y, por cada uno, su save() propaga el nuevo
        precio al fraccionado derivado si existe. Por eso no hace falta un
        segundo recorrido sobre los fraccionados.

        Devuelve una tupla (empaquetados, fraccionados) con la cantidad de
        productos actualizados de cada tipo.

        Nota de rendimiento: se recorre uno a uno y se llama a save() en lugar
        de usar un update() masivo, porque save() es lo que mantiene la
        propagación al fraccionado y la sincronización del campo "estado". Para
        el volumen de una ferretería el costo es despreciable; si el inventario
        creciera mucho, convendría pasarlo a una tarea asíncrona (RNF-03).
        """
        empaquetados = 0
        fraccionados = 0

        productos = ProductoEmpaquetado.objects.filter(precio_compra__isnull=False).select_related(
            "producto_fraccionado"
        )

        for producto in productos:
            # Se pasa la fórmula ya cargada para no consultarla en cada
            # iteración: con cientos de productos, esa consulta repetida sería
            # el costo dominante de la operación.
            producto.precio_venta = producto.calcular_precio_venta(formula=self)
            # save() sin update_fields para que la propagación al fraccionado
            # se ejecute con el precio ya actualizado.
            producto.save()
            empaquetados += 1

            if hasattr(producto, "producto_fraccionado"):
                fraccionados += 1

        return empaquetados, fraccionados

    @property
    def recalculo_activo(self):
        """
        Indica si hay un recálculo de precios en curso.

        Además de la bandera, verifica que no haya vencido: un proceso
        interrumpido dejaría la bandera encendida para siempre, y el sistema
        quedaría bloqueado sin forma de liberarlo desde la interfaz. Pasado el
        plazo, se considera abandonado y deja de bloquear.
        """
        if not self.recalculo_en_curso:
            return False

        if self.recalculo_iniciado is None:
            return False

        return timezone.now() - self.recalculo_iniciado < RECALCULO_VENCE_EN

    def iniciar_recalculo(self, usuario):
        """
        Marca el inicio del recálculo, bloqueando las operaciones con productos.

        Se guarda quién lo ejecuta para excluirlo del bloqueo: es la persona que
        está esperando el resultado y debe poder seguir viendo el sistema.
        """
        self.recalculo_en_curso = True
        self.recalculo_iniciado = timezone.now()
        self.recalculo_usuario = usuario
        # update_fields limita la escritura a estas tres columnas, para no
        # reescribir los porcentajes ni pisar un cambio hecho en paralelo.
        super().save(
            update_fields=[
                "recalculo_en_curso",
                "recalculo_iniciado",
                "recalculo_usuario",
            ]
        )

    def finalizar_recalculo(self):
        """
        Libera el bloqueo al terminar el recálculo.

        Debe llamarse siempre, incluso si el proceso falló: de ahí que en la
        vista se invoque dentro de un bloque finally.
        """
        self.recalculo_en_curso = False
        self.recalculo_iniciado = None
        self.recalculo_usuario = None
        super().save(
            update_fields=[
                "recalculo_en_curso",
                "recalculo_iniciado",
                "recalculo_usuario",
            ]
        )


class CategoriaProducto(models.Model):
    """
    Categoría a la que pertenece un producto: Herramientas, Fijaciones,
    Pinturas, Electricidad.

    Pasa a ser una tabla propia en lugar de un texto libre en cada producto por
    dos motivos:

      1. Evita las variantes del mismo valor. Con texto libre, "Pinturas",
         "pinturas" y "Pintura" conviven como categorías distintas, y el filtro
         del inventario termina ofreciendo tres opciones para lo mismo.
      2. Permite gestionarlas desde la interfaz: renombrar una categoría
         actualiza todos sus productos de una vez, sin recorrerlos uno por uno.
    """

    nombre = models.CharField(
        "nombre",
        max_length=60,
        unique=True,
        help_text="Nombre de la categoría. No puede repetirse.",
    )
    creada = models.DateTimeField("fecha de creación", auto_now_add=True)

    class Meta:
        verbose_name = "categoría de producto"
        verbose_name_plural = "categorías de producto"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

    def productos_asignados(self):
        """
        Productos empaquetados activos que tienen esta categoría asignada.

        Solo se consultan los empaquetados: la categoría del fraccionado no se
        edita por separado, sino que refleja siempre la de su paquete de origen.
        Incluir ambos duplicaría cada producto en la lista de bloqueo al
        intentar eliminar la categoría.
        """
        return self.productoempaquetados.filter(activo=True).order_by("nombre")


class ProductoBase(models.Model):
    """
    Atributos y comportamiento comunes a todos los productos del inventario.

    Es una clase abstracta: no crea tabla en la base de datos. Django copia sus
    campos a cada modelo concreto que la herede.

    Incluye el precio de venta, que ambos tipos almacenan como columna propia.
    Lo que difiere es cómo se calcula: el empaquetado aplica la fórmula sobre su
    precio de compra, y el fraccionado divide el precio del paquete de origen
    por su contenido. Cada subclase lo resuelve en su propio save().
    """

    # ---- Opciones de medición ----
    # Define si el producto se cuenta por unidades o se pesa. Es determinante
    # para el cálculo del precio del fraccionado derivado (RF-02).
    class Medicion(models.TextChoices):
        UNIDADES = "unidades", "Unidades"
        PESO = "peso", "Peso"

    es_expirable = models.BooleanField(
        "expira",
        default=False,
        help_text=(
            "Indica si el producto tiene fecha de vencimiento. Habilita los "
            "descuentos por expiración (RF-09)."
        ),
    )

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
    # %(class)s se reemplaza por el nombre de cada subclase, de modo que ambos
    # modelos obtengan una relación inversa con nombre distinto. Sin eso, Django
    # rechazaría los nombres duplicados entre subclases.
    #
    # PROTECT impide borrar una categoría que todavía tenga productos: es una
    # red de seguridad a nivel de base de datos. La comprobación amigable, con
    # el listado de productos afectados, la hace la vista antes de llegar acá.
    categoria = models.ForeignKey(
        "inventario.CategoriaProducto",
        on_delete=models.PROTECT,
        related_name="%(class)ss",
        verbose_name="categoría",
        null=True,
        blank=True,
    )
    tamano = models.CharField(
        "tamaño",
        max_length=60,
        blank=True,
        help_text="Dimensión o presentación física: 6x40 mm, 500 g, 4 L.",
    )

    # ---- Precio de venta ----
    # Se almacena como columna en ambos tipos, y no se calcula al vuelo, para
    # poder ordenar, filtrar y agregar por precio directamente en la base de
    # datos: algo que los informes de ventas van a necesitar (RF-15).
    #
    # Cuatro decimales y no dos: el precio de un fraccionado puede ser una
    # fracción muy pequeña del precio del paquete (un tornillo de una caja de
    # 250). Con dos decimales, muchos productos redondearían a cero.
    #
    # editable=False porque nunca se carga a mano: lo calcula el save() de cada
    # subclase a partir de la fórmula vigente y del precio de compra.
    precio_venta = models.DecimalField(
        "precio de venta",
        max_digits=14,
        decimal_places=4,
        null=True,
        blank=True,
        editable=False,
        help_text=("Calculado automáticamente al guardar (CU-08). No se edita a mano."),
    )

    medicion = models.CharField(
        "medición",
        max_length=15,
        choices=Medicion.choices,
        default=Medicion.UNIDADES,
    )

    # ---- Stock ----
    # Entero en la clase base porque los paquetes cerrados no se fraccionan: no
    # existen 3,5 cajas de tornillos. ProductoFraccionado lo sobreescribe con un
    # campo decimal, ya que el stock a granel sí admite fracciones.
    cantidad_stock = models.PositiveIntegerField("cantidad en stock", default=0)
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

        El umbral se consulta con getattr porque solo lo declara
        ProductoEmpaquetado: los fraccionados no lo tienen, ya que sus unidades
        se reponen abriendo paquetes y no pidiéndolas al proveedor. Sin umbral,
        el valor por defecto de cero deja únicamente dos estados posibles,
        agotado o disponible, que es lo que corresponde en ese caso.

        Se expone como método propio y no se resuelve dentro de save() para
        poder verificarlo en los tests sin necesidad de guardar en la base.
        """
        umbral = getattr(self, "umbral_minimo", 0)

        if self.cantidad_stock <= 0:
            return self.Estado.SIN_STOCK
        if self.cantidad_stock <= umbral:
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

    umbral_minimo = models.PositiveIntegerField(
        "umbral mínimo",
        default=30,
        help_text=(
            "Cuando el stock baja de este valor, el producto pasa a estado "
            "'Stock bajo' y el sistema puede disparar la reposición automática "
            "(RF-03). Configurable por producto."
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

    def save(self, *args, **kwargs):
        """
        Calcula el precio de venta y propaga los cambios al fraccionado.

        Al hacerlo en save(), cualquier alta o modificación —incluida la que
        dispara el procesamiento de un catálogo de proveedor (CU-11)— mantiene
        ambos productos alineados sin que haya que acordarse de hacerlo.
        """
        self.precio_venta = self.calcular_precio_venta()
        super().save(*args, **kwargs)
        self._propagar_al_fraccionado()

    @property
    def unidades_por_paquete_texto(self):
        """
        Descripción legible de la cantidad por paquete.

        Devuelve por ejemplo "100 unidades" o "25 kg", según la medición.
        """
        cantidad = formatear_decimal(self.cantidad_por_paquete)

        if self.medicion == self.Medicion.PESO:
            return f"{cantidad} kg"

        sufijo = "unidad" if self.cantidad_por_paquete == 1 else "unidades"
        return f"{cantidad} {sufijo}"

    @property
    def stock_texto(self):
        """Cantidad en stock, en paquetes cerrados."""
        return str(self.cantidad_stock)

    # ------------------------------------------------------------------
    # Persistencia
    # ------------------------------------------------------------------

    def calcular_precio_venta(self, formula=None):
        """
        Aplica la fórmula vigente sobre el precio de compra (CU-08).

            precio de venta = factor x precio de compra

        El parámetro formula permite pasar una instancia ya cargada, evitando
        una consulta a la base por cada producto cuando se recalculan muchos de
        una vez (ver FormulaCalculo.recalcular_todos_los_precios).
        """
        if formula is None:
            formula = FormulaCalculo.obtener()
        return formula.calcular_precio_venta(self.precio_compra)

    def _propagar_al_fraccionado(self):
        """
        Actualiza el producto fraccionado derivado, si existe.

        Propaga dos cosas: el precio de venta, que depende del precio del
        paquete, y los atributos heredados —marca, modelo, categoría, tamaño y
        medición—, que deben ser siempre los mismos en ambos.

        Sin esta propagación, cambiar la marca de una caja de tornillos dejaría
        al tornillo suelto con la marca vieja, y el sistema mostraría el mismo
        producto con dos marcas distintas según cómo se venda.

        Se consulta con hasattr porque la relación es OneToOne y opcional:
        acceder a self.producto_fraccionado cuando no existe lanza una excepción
        en lugar de devolver None.
        """
        if not hasattr(self, "producto_fraccionado"):
            return

        fraccionado = self.producto_fraccionado
        fraccionado.sincronizar_con_paquete()
        fraccionado.precio_venta = fraccionado.calcular_precio_venta()

        # Se limita la escritura a los campos afectados para no reescribir el
        # resto de las columnas ni pisar cambios hechos en paralelo. Se llama al
        # save del modelo base directamente para no volver a entrar en el
        # cálculo que ya se hizo en las dos líneas anteriores.
        campos = list(ProductoFraccionado.CAMPOS_HEREDADOS) + ["precio_venta"]
        super(ProductoFraccionado, fraccionado).save(update_fields=campos)


class ProductoFraccionado(ProductoBase):
    """
    Unidades sueltas obtenidas al abrir un producto empaquetado: tornillos de
    una caja, clavos vendidos por peso, metros de cable cortados de un rollo.

    No existe de forma independiente: siempre deriva de un ProductoEmpaquetado
    marcado como fraccionable. De ese origen toma sus precios, que no se cargan
    a mano sino que se calculan (RF-02).
    """

    SUFIJO_NOMBRE = " - a granel"

    paquete_origen = models.OneToOneField(
        ProductoEmpaquetado,
        on_delete=models.PROTECT,
        related_name="producto_fraccionado",
        verbose_name="paquete de origen",
        help_text="Producto empaquetado del cual provienen estas unidades sueltas.",
    )

    # ---- Stock con decimales ----
    # Sobreescribe los campos enteros de ProductoBase. Django permite redefinir
    # campos heredados de una clase abstracta, y acá hace falta: un producto
    # vendido por peso puede quedar con 30,5 kg en stock si alguien compró medio
    # kilo. Con un entero, esa venta redondearía y el inventario se desviaría de
    # la realidad física del almacén.
    #
    # Tres decimales permiten registrar hasta el gramo (0,001 kg). Los productos
    # fraccionados por unidad usan el mismo campo con valores enteros: unificar
    # el tipo evita tener dos columnas de stock según la medición.
    cantidad_stock = models.DecimalField(
        "cantidad en stock",
        max_digits=12,
        decimal_places=3,
        default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
    )

    CAMPOS_HEREDADOS = (
        "marca",
        "modelo",
        "categoria",
        "tamano",
        "medicion",
        "es_expirable",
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
    # Cálculo de precios
    #
    # Ambos derivan del paquete de origen dividiendo por su contenido. El
    # divisor es cantidad_por_paquete, que ya viene expresada en la unidad de
    # venta: cantidad de unidades si se cuenta, o kilogramos si se pesa.
    # ------------------------------------------------------------------

    def save(self, *args, **kwargs):
        """
        Sincroniza los atributos heredados y calcula el precio antes de guardar.

        El fraccionado no tiene precio de compra propio: no se compra por
        separado, sino que se obtiene al abrir un paquete. Lo único que se
        calcula es su precio de venta, dividiendo el del paquete de origen por
        su contenido (RF-02).

        Cubre el alta y cualquier modificación del propio fraccionado. Cuando el
        cambio se origina en el paquete, la actualización llega por la
        propagación que hace el save() del empaquetado.
        """
        self.sincronizar_con_paquete()
        self.precio_venta = self.calcular_precio_venta()
        super().save(*args, **kwargs)

    def sincronizar_con_paquete(self):
        """
        Copia desde el paquete de origen los atributos que no son propios.

        Se copian en lugar de leerse al vuelo porque el inventario filtra por
        marca, categoría y tamaño directamente en la base de datos (RF-05), y
        eso exige que sean columnas reales de la tabla del fraccionado. La
        contrapartida —mantenerlos sincronizados— se resuelve acá y en la
        propagación que hace el save() del empaquetado.

        No guarda: quien llama decide cuándo persistir.
        """
        for campo in self.CAMPOS_HEREDADOS:
            setattr(self, campo, getattr(self.paquete_origen, campo))

    def _dividir_por_contenido(self, monto):
        """
        Divide un monto del paquete por su contenido, obteniendo el valor
        correspondiente a una unidad suelta.

        Devuelve None si el monto no está definido o si el contenido es cero,
        caso este último que rompería el cálculo con una división por cero.
        """
        if monto is None:
            return None

        contenido = self.paquete_origen.cantidad_por_paquete
        if not contenido:
            return None

        return (monto / contenido).quantize(CENTAVOS)

    def calcular_precio_venta(self, formula=None):
        """
        Precio de venta de una unidad suelta (RF-02).

            precio de venta del paquete / contenido del paquete

        Se deriva del precio de VENTA del paquete y no de aplicar la fórmula
        sobre el precio de compra propio. Matemáticamente ambos caminos dan el
        mismo resultado, pero derivarlo del paquete garantiza que los dos
        precios nunca puedan discrepar por diferencias de redondeo.

        El parámetro formula existe por compatibilidad con la firma del
        empaquetado, para que ambos modelos se puedan tratar igual al recalcular
        precios en lote. Acá no se usa, porque el factor ya está aplicado en el
        precio del paquete.
        """
        return self._dividir_por_contenido(self.paquete_origen.precio_venta)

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

    @property
    def stock_texto(self):
        """
        Cantidad en stock, formateada según la medición.

        Los productos por unidad se muestran como enteros (340), y los medidos
        por peso conservan los decimales que tengan, sin ceros sobrantes:
        30,5 kg se muestra como "30,5" y no como "30,500".
        """
        if self.medicion == self.Medicion.PESO:
            return formatear_decimal(self.cantidad_stock)

        return str(int(self.cantidad_stock))

    # ------------------------------------------------------------------
    # Validación
    # ------------------------------------------------------------------

    def clean(self):
        """
        Verifica que el paquete de origen sea válido antes de guardar.

        Un producto fraccionado solo puede derivar de un empaquetado marcado
        como fraccionable: si el paquete no está pensado para abrirse (un
        martillo, una llave), no tiene sentido generar unidades sueltas de él.
        """
        super().clean()

        if self.paquete_origen_id and not self.paquete_origen.es_fraccionable:
            raise ValidationError(
                {"paquete_origen": ("El paquete de origen debe estar marcado como fraccionable.")}
            )

    @classmethod
    def crear_desde_paquete(cls, paquete, codigo):
        """
        Da de alta el fraccionado derivado de un paquete recién creado (CU-04).

        El nombre se compone a partir del paquete y el resto de los atributos se
        copian de él al guardar. Solo el código lo aporta el usuario: es el que
        va a escanearse en el mostrador al vender unidades sueltas, así que no
        puede derivarse automáticamente del paquete.

        El stock arranca en cero: no hay unidades sueltas hasta que alguien abra
        un paquete (CU-10).

        Se implementa como método de clase y no como función suelta para que la
        regla de composición del nombre viva junto al modelo que la usa.
        """
        return cls.objects.create(
            codigo=codigo,
            nombre=f"{paquete.nombre}{cls.SUFIJO_NOMBRE}",
            paquete_origen=paquete,
            cantidad_stock=0,
        )
