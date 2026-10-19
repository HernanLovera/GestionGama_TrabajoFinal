from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.inventario.models import Producto

CENTAVOS = Decimal("0.01")
CIEN = Decimal("100")

# Año bisiesto de referencia para validar combinaciones de día y mes.
#
# Los plazos no tienen año, pero hay que verificar que la fecha exista: el 31 de
# febrero no es válido en ningún calendario. Se usa un año bisiesto para que el
# 29 de febrero sí se acepte.
YEAR_REFERENCIA = 2024


class Descuento(models.Model):
    """
    Los campos y el comportamiento que comparten los dos tipos de
    descuento: el nombre, el porcentaje, y la forma de saber a cuál de los
    dos tipos concretos pertenece cada registro.

    No se usa directamente: todo descuento se crea como DescuentoPlazo o
    como DescuentoExpiracion, que heredan de esta clase.
    """

    nombre = models.CharField(
        "Nombre",
        max_length=100,
    )
    porcentaje_desc = models.PositiveIntegerField(
        "Porcentaje de descuento (%)",
        validators=(MinValueValidator(1), MaxValueValidator(99)),
        help_text="Porcentaje de descuento que se le aplicará a un producto.",
    )

    class Meta:
        verbose_name = "Descuento"
        verbose_name_plural = "Descuentos"
        ordering = ["-id"]

    def __str__(self):
        return f"{self.nombre} - {self.porcentaje_desc}"

    @property
    def obtener_inst_hija(self):
        """
        Devuelve la instancia concreta —por plazo o por expiración— que
        corresponde a este descuento.

        Django guarda cada tipo en su propia tabla, apuntando a la misma
        fila base, así que hay que probar cuál de las dos relaciones
        existe: si no es un DescuentoPlazo, tiene que ser un
        DescuentoExpiracion.
        """
        try:
            return self.descuentoplazo
        except DescuentoPlazo.DoesNotExist:
            return self.descuentoexpiracion


class DescuentoPlazo(Descuento):
    """
    Un descuento que rige entre dos fechas del año, y que puede aplicarse a
    varios productos a la vez (RF-08).

    SIN AÑO EN LAS FECHAS

    El plazo se define solo con día y mes, sin año, porque se repite todas
    las temporadas: una liquidación de invierno vale para todos los
    inviernos. Ponerle un año fijo obligaría a recrear el descuento cada
    temporada, y a acordarse de hacerlo a tiempo.

    Eso tiene una consecuencia a la hora de comparar fechas: no se pueden
    restar directamente. Hay que comparar tuplas (mes, día), y además
    contemplar el caso especial de un rango que cruza el fin de año, como
    una liquidación de verano que empieza en diciembre y termina en marzo.
    """

    # ---- Rango de fechas, sin año ----
    dia_inicio = models.PositiveSmallIntegerField(
        "Día de inicio",
        validators=[MinValueValidator(1), MaxValueValidator(31)],
    )
    mes_inicio = models.PositiveSmallIntegerField(
        "Mes de inicio",
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )
    dia_fin = models.PositiveSmallIntegerField(
        "Día de finalización",
        validators=[MinValueValidator(1), MaxValueValidator(31)],
    )
    mes_fin = models.PositiveSmallIntegerField(
        "Mes de finalización",
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )
    estado_descuento = models.BooleanField(
        "Estado",
        default=True,
        editable=False,
        help_text="Indica si un descuento se encuentra activado o no.",
    )

    productos_afectados = models.ManyToManyField(
        Producto,
        related_name="descuento_plazo",
        verbose_name="Producto afectado",
        help_text="Producto/s a los que le afectarán el descuento.",
    )

    class Meta:
        verbose_name = "Descuento por plazo"
        verbose_name_plural = "Descuentos por plazo"
        ordering = ["-id"]

    @property
    def activo(self):
        """
        Dice si el descuento está activado, tal como quedó la última vez
        que alguien lo prendió o apagó desde el listado.

        Se llama "activo" y no "estado_descuento" a propósito: así, el
        listado (la función _leer de descuentos.py) puede leer el mismo
        nombre de campo en las dos pestañas, sin necesitar saber de qué
        tipo de descuento se trata cada fila.
        """
        return self.estado_descuento

    @property
    def inicio_texto(self):
        """La fecha de inicio del plazo, ya formateada como DD/MM para mostrarla en pantalla."""
        return f"{self.dia_inicio:02d}/{self.mes_inicio:02d}"

    @property
    def fin_texto(self):
        """La fecha de fin del plazo, ya formateada como DD/MM para mostrarla en pantalla."""
        return f"{self.dia_fin:02d}/{self.mes_fin:02d}"

    @property
    def year_cruza(self):
        """
        Dice si el rango del plazo cruza de un año al siguiente.

        Un plazo que va de diciembre a febrero es perfectamente válido y
        bastante habitual —la temporada de verano—, pero en el calendario
        su fecha de inicio queda "después" que su fecha de fin, así que
        este caso hay que detectarlo aparte.
        """
        return (self.mes_inicio, self.dia_inicio) > (self.mes_fin, self.dia_fin)

    def esta_vigente(self, hoy=None):
        """
        Dice si la fecha de hoy cae dentro del rango del plazo.

        Se comparan tuplas (mes, día), porque ordenan igual que el
        calendario.

        Hay dos casos posibles: un rango que no cruza el fin de año, donde
        hoy tiene que estar entre ambos extremos, y uno que sí lo cruza,
        donde la condición se invierte. Sin contemplar el segundo caso, un
        descuento de verano jamás figuraría como vigente.
        """
        if hoy is None:
            hoy = date.today()

        inicio = (self.mes_inicio, self.dia_inicio)
        fin = (self.mes_fin, self.dia_fin)
        actual = (hoy.month, hoy.day)

        if self.year_cruza:
            return actual >= inicio or actual <= fin

        return inicio <= actual <= fin

    @property
    def se_esta_aplicando(self):
        """
        Dice si el descuento se está aplicando justo en este momento.

        Hacen falta las dos condiciones juntas: que el plazo esté activado
        y que la fecha de hoy caiga dentro del rango. Son cosas distintas
        —un plazo puede estar activado pero fuera de temporada, o en
        temporada pero desactivado—, y para que no se confundan es que la
        columna Estado del listado las muestra por separado.
        """
        return self.estado_descuento and self.esta_vigente()

    # ---- Productos ----

    @property
    def cantidad_productos(self):
        """Cuántos productos están alcanzados por este descuento."""
        return self.productos_afectados.count()

    def precio_rebajado(self, producto):
        """
        Calcula cuánto costaría un producto si se le aplica este
        descuento.

        El resultado no se guarda en ningún lado: se calcula cada vez que
        se consulta, porque el precio de venta del producto cambia cada
        vez que se modifica la fórmula (RF-06). Si el precio rebajado
        quedara guardado, en algún momento mostraría una oferta que ya no
        corresponde a la realidad.
        """
        precio = producto.precio_venta
        if precio is None:
            return None

        factor = (CIEN - self.porcentaje_desc) / CIEN
        return (precio * factor).quantize(CENTAVOS)

    # ---- Validación ----

    def clean(self):
        """
        Comprueba que las dos fechas del plazo existan realmente en el
        calendario.

        Los validadores de cada campo por separado ya cubren los rangos
        —día entre 1 y 31, mes entre 1 y 12— pero no la combinación de los
        dos: el 31 de febrero pasa esas dos validaciones sin problema, y
        sin embargo esa fecha no existe.
        """
        super().clean()

        for dia, mes, campo, etiqueta in (
            (self.dia_inicio, self.mes_inicio, "dia_inicio", "inicio"),
            (self.dia_fin, self.mes_fin, "dia_fin", "finalización"),
        ):
            if dia is None or mes is None:
                continue

            try:
                date(YEAR_REFERENCIA, mes, dia)
            except ValueError:
                raise ValidationError(
                    {
                        campo: (
                            f"La fecha de {etiqueta} no existe: "
                            f"{dia:02d}/{mes:02d} no es un día válido."
                        )
                    }
                )


class DescuentoExpiracion(Descuento):
    """
    Un descuento que se activa solo cuando a algún lote del producto le
    quedan pocos días para vencer (RF-09).

    A diferencia del descuento por plazo, a este no lo prende ni lo apaga
    ninguna decisión comercial, sino el simple paso del tiempo: el sistema
    lo aplica automáticamente en cuanto algún lote entra en la ventana de
    anticipación configurada.

    Su razón de ser es liquidar la mercadería antes de que se pierda. Por
    eso se asocia siempre a un único producto: la ventana de anticipación
    depende de la vida útil de cada mercadería en particular, y un
    descuento que abarcara varios productos no tendría forma de elegir
    cuál usar.
    """

    dias_anticipacion = models.PositiveSmallIntegerField(
        "Dias de anticipacion",
        null=False,
        blank=False,
        help_text="Dias de anticipacion con los que se activará el descuento automáticamente.",
    )

    producto = models.OneToOneField(
        Producto,
        on_delete=models.PROTECT,
        related_name="descuento_expiracion",
        verbose_name="Producto asociado",
    )

    class Meta:
        verbose_name = "Descuento por expiración"
        verbose_name_plural = "Descuentos por expiración"
        ordering = ["-id"]

    # ---- Estado ----

    @property
    def activo(self):
        """
        Dice si el descuento está activo, algo que en este caso se deduce
        de si tiene lotes cargados.

        A diferencia del plazo, a este descuento nadie lo prende ni lo
        apaga a mano: cargarle un lote ya expresa la intención de que rija
        sobre esa mercadería, y quitarle todos los lotes se la retira.

        Se llama "activo", igual que en el plazo, para que los templates
        que muestran el estado funcionen igual en las dos pestañas, sin
        necesidad de saber cuál lo calcula al vuelo y cuál lo tiene
        guardado en la base.
        """
        return self.lotes.exists()

    @property
    def se_esta_aplicando(self):
        """
        Dice si el descuento se está aplicando justo en este momento.

        Para eso alcanza con que algún lote haya entrado en la ventana de
        anticipación. Un lote que ya venció no cuenta: esa mercadería no
        debería venderse más, ni siquiera con descuento.
        """
        return any(lote.en_ventana(self.dias_anticipacion) for lote in self.lotes.all())

    @property
    def cantidad_lotes(self):
        """Cuántos lotes tiene cargados este descuento, para mostrarlo en el listado."""
        return self.lotes.count()

    # ---- Precios ----

    @property
    def precio_venta(self):
        """El precio de venta del producto, sin aplicarle todavía este descuento."""
        return self.producto.precio_venta

    @property
    def precio_rebajado(self):
        """El precio final del producto, una vez aplicado el descuento."""

        if self.precio_venta is None:
            return None

        factor = (CIEN - self.porcentaje_desc) / CIEN
        return (self.precio_venta * factor).quantize(CENTAVOS)

    # ---- Lotes ----

    @property
    def unidades_en_lotes(self):
        """
        La suma de las unidades cargadas en todos los lotes de este
        descuento.

        Se calcula con una agregación en la base de datos, en vez de
        recorrer los lotes uno por uno en Python: esta cuenta se consulta
        en cada intento de validar el alta de un lote, así que conviene
        que sea liviana.
        """
        total = self.lotes.aggregate(total=models.Sum("cantidad"))["total"]
        return total or 0

    @property
    def unidades_sin_lote(self):
        """
        Cuántas unidades del producto todavía no están asignadas a ningún
        lote.

        Es el margen que queda disponible para cargar lotes nuevos: la
        suma de todos los lotes no puede superar el stock real, porque
        cada lote representa mercadería física que de verdad está en el
        almacén.
        """
        disponible = int(self.producto.cantidad_stock) - self.unidades_en_lotes
        return max(0, disponible)

    def consumir(self, cantidad):
        """
        Descuenta unidades de los lotes, empezando siempre por el que está
        más cerca de vencer.

        Se llama al registrar una venta del producto: si el stock baja,
        los lotes tienen que bajar con él, porque en el fondo representan
        la misma mercadería contada de otra manera.

        El orden en que se consumen no es arbitrario: se gasta primero lo
        que antes se va a perder, que es el criterio de rotación habitual
        en cualquier depósito.

        Returns:
            int: las unidades que no se pudieron descontar por falta de
            lotes suficientes.
        """
        unidades_vendidas = int(cantidad)

        for lote in self.lotes.order_by("fecha_expiracion"):
            if unidades_vendidas <= 0:
                break

            if lote.cantidad > unidades_vendidas:
                lote.cantidad -= unidades_vendidas
                lote.save(update_fields=["cantidad"])
                unidades_vendidas = 0
            else:
                unidades_vendidas -= lote.cantidad
                lote.delete()

        return unidades_vendidas

    def limpiar_lotes_vencidos(self):
        """Borra los lotes de este descuento cuya fecha de vencimiento ya pasó."""
        vencidos = self.lotes.filter(fecha_expiracion__lt=date.today())
        cantidad = vencidos.count()

        if cantidad:
            vencidos.delete()

        return cantidad

    @classmethod
    def limpiar_vencidos_de_todos(cls):
        """
        Borra los lotes vencidos de todos los descuentos por expiración, sin
        distinguir a cuál pertenece cada uno.

        Se resuelve con una única consulta a la base, en lugar de recorrer
        los descuentos uno por uno y llamar a limpiar_lotes_vencidos() en
        cada uno.
        """
        vencidos = Lote.objects.filter(fecha_expiracion__lt=date.today())
        cantidad = vencidos.count()

        if cantidad:
            vencidos.delete()

        return cantidad

    # ---- Validación ----

    def clean(self):
        """
        Comprueba que el producto asociado tenga fecha de vencimiento.

        Sin fecha de vencimiento no hay nada que anticipar, y el descuento
        nunca podría llegar a dispararse.

        Se consulta producto_id y no producto directamente: si el
        formulario ya rechazó el producto en su propia validación, la
        relación quedó sin asignar, y acceder a producto lanzaría una
        excepción en lugar de dejar que el error de ese campo llegue
        tranquilamente al usuario.
        """
        super().clean()

        if not self.producto_id:
            return

        if not self.producto.es_expirable:
            raise ValidationError(
                {"producto": "El producto elegido no tiene fecha de vencimiento."}
            )


class Lote(models.Model):
    """
    Una partida de mercadería con su propia fecha de vencimiento (RF-09).

    Existe como una entidad separada del producto porque dos compras del
    mismo producto pueden vencer en momentos distintos: veinte bolsas de
    cemento recibidas en marzo y otras treinta recibidas en agosto no
    comparten la misma fecha límite.

    Si el vencimiento se guardara en el producto, habría que elegir una
    sola fecha para todo el stock, y el descuento por expiración se
    activaría antes o después de lo debido para buena parte de la
    mercadería.
    """

    descuento = models.ForeignKey(
        DescuentoExpiracion,
        on_delete=models.CASCADE,
        related_name="lotes",
        verbose_name="descuento",
    )

    fecha_expiracion = models.DateField(
        "Fecha de expiración",
        help_text="Día, mes y año en que vence este lote de mercadería.",
    )

    cantidad = models.PositiveIntegerField(
        "Cantidad en stock",
        validators=[MinValueValidator(1)],
    )

    class Meta:
        verbose_name = "lote"
        verbose_name_plural = "lotes"
        # Orden por vencimiento: lo que primero se pierde es lo primero que hay
        # que mirar.
        ordering = ["fecha_expiracion"]

    def __str__(self):
        return f"{self.cantidad} u. vence {self.fecha_expiracion:%d/%m/%Y}"

    @property
    def dias_restantes(self):
        """
        Cuántos días faltan para que este lote venza.

        Sale negativo si ya venció, y ese dato no se descarta a propósito:
        permite distinguir un lote que todavía está por vencer de uno que
        ya debería haberse retirado del estante.
        """
        return (self.fecha_expiracion - date.today()).days

    @property
    def vencido(self):
        """Dice si la fecha de vencimiento de este lote ya pasó."""
        return self.dias_restantes < 0

    def en_ventana(self, dias_anticipacion):
        """
        Dice si este lote ya entró en la ventana que dispara el descuento.

        Hacen falta dos condiciones a la vez: que falte menos tiempo que
        el plazo de anticipación configurado, y que todavía no haya
        vencido. Un lote vencido queda afuera a propósito, porque esa
        mercadería ya no debería venderse, ni siquiera con descuento.
        """
        return not self.vencido and self.dias_restantes <= dias_anticipacion

    def clean(self):
        """
        Comprueba que la fecha de vencimiento esté en el futuro.

        Un lote que vence justo hoy tampoco sirve: el descuento existe
        para dar margen de venta antes de que la mercadería se pierda, y
        si vence hoy ese margen ya se agotó.
        """
        super().clean()

        if self.fecha_expiracion and self.fecha_expiracion <= date.today():
            raise ValidationError(
                {"fecha_expiracion": "La fecha de expiración debe ser posterior a hoy."}
            )
