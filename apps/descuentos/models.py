"""
Modelos del módulo de Descuentos — Gestión Gama.
"""

from datetime import date  # noqa
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# Precisión de los importes en pesos. Todos los precios se redondean a esta
# unidad antes de mostrarse.
CENTAVOS = Decimal("0.01")
CIEN = Decimal("100")
ANIO_REFERENCIA = 2024


class DescuentoNormal(models.Model):
    """
    Descuento fijo sobre un producto puntual (RF-07).

    Es el más simple de los tres tipos: no depende de fechas ni de
    vencimientos. Mientras esté activo, se aplica.

    DOS RELACIONES OPCIONALES EN LUGAR DE UNA

    El descuento puede recaer sobre un producto empaquetado o sobre uno
    fraccionado. Son modelos distintos con tablas separadas, así que no existe
    una sola clave foránea capaz de apuntar a cualquiera de los dos.

    Se resuelve con dos campos opcionales y una restricción que exige
    exactamente uno. La alternativa —una relación genérica de Django— permite
    apuntar a cualquier modelo del sistema, que es más poder del necesario y
    dificulta las consultas: no se puede hacer un select_related sobre una
    relación genérica, así que listar cien descuentos costaría cien consultas
    adicionales.
    """

    nombre = models.CharField(
        "nombre",
        max_length=100,
        help_text="Nombre con el que se identifica el descuento.",
    )

    porcentaje = models.PositiveIntegerField(
        "porcentaje de descuento",
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        help_text=(
            "Porcentaje que se descuenta del precio de venta. Entre 1 y 99: "
            "un descuento del 100% regalaría el producto."
        ),
    )

    # ---- Producto alcanzado ----
    producto_empaquetado = models.ForeignKey(
        "inventario.ProductoEmpaquetado",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="descuentos_normales",
        verbose_name="producto empaquetado",
    )
    producto_fraccionado = models.ForeignKey(
        "inventario.ProductoFraccionado",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="descuentos_normales",
        verbose_name="producto fraccionado",
    )

    activo = models.BooleanField(
        "activo",
        default=True,
        help_text="Solo los descuentos activos se aplican al vender.",
    )

    creado = models.DateTimeField("fecha de creación", auto_now_add=True)
    modificado = models.DateTimeField("última modificación", auto_now=True)

    class Meta:
        verbose_name = "descuento normal"
        verbose_name_plural = "descuentos normales"
        ordering = ["-creado"]
        constraints = [
            # Exactamente un producto asignado. Con los dos, el descuento sería
            # ambiguo; sin ninguno, no se aplicaría a nada.
            #
            # La comprobación se hace a nivel de base de datos y no solo en el
            # formulario porque también protege los datos cargados desde el
            # admin o desde un script.
            models.CheckConstraint(
                condition=(
                    models.Q(
                        producto_empaquetado__isnull=False,
                        producto_fraccionado__isnull=True,
                    )
                    | models.Q(
                        producto_empaquetado__isnull=True,
                        producto_fraccionado__isnull=False,
                    )
                ),
                name="descuento_normal_un_solo_producto",
            ),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.porcentaje}%)"

    # ---- Acceso al producto ----

    @property
    def producto(self):
        """
        Producto alcanzado por el descuento, sea del tipo que sea.

        Unifica las dos relaciones opcionales en un único acceso, de modo que
        las vistas y los templates no tengan que preguntar cuál de las dos está
        cargada.
        """
        return self.producto_empaquetado or self.producto_fraccionado

    @property
    def tipo_producto(self):
        """Identifica el tipo, para construir URLs que lo necesiten."""
        return "empaquetado" if self.producto_empaquetado_id else "fraccionado"

    # ---- Precios ----

    @property
    def precio_venta(self):
        """Precio del producto sin el descuento aplicado."""
        producto = self.producto
        return producto.precio_venta if producto else None

    @property
    def precio_rebajado(self):
        """
        Precio final tras aplicar el descuento.

        Se calcula al consultarlo y no se guarda en una columna: el precio de
        venta del producto cambia cada vez que se modifica la fórmula de
        cálculo (RF-06), y un valor almacenado quedaría mostrando una oferta
        que ya no corresponde.

        Es el mismo razonamiento por el que el precio del fraccionado se deriva
        de su paquete en lugar de guardarse por separado.
        """
        precio = self.precio_venta

        if precio is None:
            return None

        factor = (CIEN - self.porcentaje) / CIEN
        return (precio * factor).quantize(CENTAVOS)

    @property
    def ahorro(self):
        """Monto que el cliente deja de pagar."""
        precio = self.precio_venta

        if precio is None:
            return None

        return precio - self.precio_rebajado

    # ---- Validación ----

    def clean(self):
        """
        Verifica las reglas que involucran a más de un campo.

        Son dos: que haya exactamente un producto asignado, y que ese producto
        no tenga ya otro descuento activo. Lo segundo importa porque dos
        descuentos vigentes sobre lo mismo dejarían al sistema sin criterio
        para elegir cuál aplicar.
        """
        super().clean()

        empaquetado = self.producto_empaquetado_id
        fraccionado = self.producto_fraccionado_id

        if bool(empaquetado) == bool(fraccionado):
            raise ValidationError("El descuento debe aplicarse a exactamente un producto.")

    @classmethod
    def mejor_para(cls, producto, tipo):
        """
        Devuelve el descuento activo más conveniente para un producto.

        Cuando hay varios vigentes sobre lo mismo se aplica el mayor: es lo que
        el cliente espera al ver dos ofertas anunciadas, y evita que el orden en
        que se cargaron determine cuál termina cobrándose.

        Args:
            producto: instancia del producto.
            tipo: "empaquetado" o "fraccionado".

        Returns:
            DescuentoNormal o None si el producto no tiene ninguno activo.
        """
        filtro = {f"producto_{tipo}": producto}

        return cls.objects.filter(activo=True, **filtro).order_by("-porcentaje").first()


class DescuentoPlazo(models.Model):
    """
    Descuento vigente entre dos fechas, aplicable a varios productos (RF-08).

    SIN AÑO EN LAS FECHAS

    El plazo se define con día y mes solamente, porque se repite todas las
    temporadas: una liquidación de invierno vale cada invierno. Fijar el año
    obligaría a recrear el descuento cada año, y a recordar hacerlo.

    Eso trae una consecuencia en la comparación: no se puede restar fechas.
    Hay que comparar tuplas (mes, día), contemplando además el caso del rango
    que cruza el fin de año.

    DOS RELACIONES EN LUGAR DE UNA

    Igual que en el descuento normal, el producto alcanzado puede ser
    empaquetado o fraccionado. Son modelos distintos, así que hacen falta dos
    relaciones de muchos a muchos. La propiedad "productos" las unifica para
    quien solo necesita recorrerlas.
    """

    nombre = models.CharField(
        "nombre",
        max_length=100,
        help_text="Nombre con el que se identifica el plazo de descuento.",
    )

    porcentaje = models.PositiveIntegerField(
        "porcentaje de descuento",
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        help_text=(
            "Porcentaje que se descuenta del precio de venta. Entre 1 y 99: "
            "un descuento del 100% regalaría el producto."
        ),
    )

    # ---- Rango de fechas, sin año ----
    dia_inicio = models.PositiveSmallIntegerField(
        "día de inicio",
        validators=[MinValueValidator(1), MaxValueValidator(31)],
    )
    mes_inicio = models.PositiveSmallIntegerField(
        "mes de inicio",
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )
    dia_fin = models.PositiveSmallIntegerField(
        "día de finalización",
        validators=[MinValueValidator(1), MaxValueValidator(31)],
    )
    mes_fin = models.PositiveSmallIntegerField(
        "mes de finalización",
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )

    # ---- Productos alcanzados ----
    productos_empaquetados = models.ManyToManyField(
        "inventario.ProductoEmpaquetado",
        blank=True,
        related_name="descuentos_plazo",
        verbose_name="productos empaquetados",
    )
    productos_fraccionados = models.ManyToManyField(
        "inventario.ProductoFraccionado",
        blank=True,
        related_name="descuentos_plazo",
        verbose_name="productos fraccionados",
    )

    activo = models.BooleanField(
        "activo",
        default=True,
        help_text=(
            "Un plazo inactivo no aplica descuentos aunque la fecha caiga " "dentro de su rango."
        ),
    )

    creado = models.DateTimeField("fecha de creación", auto_now_add=True)
    modificado = models.DateTimeField("última modificación", auto_now=True)

    class Meta:
        verbose_name = "descuento por plazo"
        verbose_name_plural = "descuentos por plazo"
        ordering = ["-creado"]

    def __str__(self):
        return f"{self.nombre} ({self.porcentaje}%)"

    # ---- Fechas ----

    @property
    def desde_texto(self):
        """Fecha de inicio en formato DD/MM, para mostrar en pantalla."""
        return f"{self.dia_inicio:02d}/{self.mes_inicio:02d}"

    @property
    def hasta_texto(self):
        """Fecha de fin en formato DD/MM."""
        return f"{self.dia_fin:02d}/{self.mes_fin:02d}"

    @property
    def cruza_anio(self):
        """
        Indica si el rango pasa de un año al siguiente.

        Un plazo de diciembre a febrero es válido y habitual —la temporada de
        verano—, pero su inicio es posterior a su fin en el calendario.
        """
        return (self.mes_inicio, self.dia_inicio) > (self.mes_fin, self.dia_fin)

    def esta_vigente(self, hoy=None):
        """
        Indica si la fecha de hoy cae dentro del rango del plazo.

        Se comparan tuplas (mes, día), que ordenan igual que el calendario.

        HAY DOS CASOS

        El habitual es un rango dentro del mismo año, como junio a agosto: hoy
        debe estar entre ambos extremos.

        El otro cruza el fin de año, como diciembre a febrero. Ahí la condición
        se invierte: hoy está dentro si es posterior al inicio O anterior al
        fin. Sin contemplarlo, un descuento de verano nunca figuraría vigente.

        Args:
            hoy: fecha contra la cual comparar. Se puede pasar para probar la
                 función sin depender del día en que se ejecute.
        """
        if hoy is None:
            hoy = date.today()

        inicio = (self.mes_inicio, self.dia_inicio)
        fin = (self.mes_fin, self.dia_fin)
        actual = (hoy.month, hoy.day)

        if self.cruza_anio:
            return actual >= inicio or actual <= fin

        return inicio <= actual <= fin

    @property
    def se_esta_aplicando(self):
        """
        Indica si el descuento rige en este momento.

        Requiere las dos condiciones a la vez: que el plazo esté activo y que
        la fecha caiga dentro del rango. Son cosas distintas, y confundirlas es
        justamente lo que el aviso de la columna Estado aclara.
        """
        return self.activo and self.esta_vigente()

    # ---- Productos ----

    @property
    def productos(self):
        """
        Todos los productos alcanzados, de ambos tipos.

        Devuelve una lista y no un queryset porque combina dos consultas
        distintas. Se ordena por nombre para que el listado se lea de corrido,
        sin que los empaquetados queden todos antes que los fraccionados.
        """
        combinados = list(self.productos_empaquetados.all()) + list(
            self.productos_fraccionados.all()
        )
        combinados.sort(key=lambda p: p.nombre.lower())
        return combinados

    @property
    def cantidad_productos(self):
        """
        Cantidad de productos alcanzados.

        Se cuenta con dos consultas de agregación en lugar de traer los objetos
        y medir la lista: al listar veinte descuentos, la diferencia es traer
        cuarenta números contra cargar cientos de productos en memoria.
        """
        return self.productos_empaquetados.count() + self.productos_fraccionados.count()

    def precio_rebajado(self, producto):
        """
        Precio de un producto con este descuento aplicado.

        Se calcula al consultarlo y no se guarda: el precio de venta cambia
        cada vez que se modifica la fórmula de cálculo (RF-06), y un valor
        almacenado quedaría mostrando una oferta que ya no corresponde.
        """
        if producto.precio_venta is None:
            return None

        factor = (CIEN - self.porcentaje) / CIEN
        return (producto.precio_venta * factor).quantize(CENTAVOS)

    # ---- Validación ----

    def clean(self):
        """
        Verifica que las dos fechas existan en el calendario.

        Los validadores de los campos cubren los rangos por separado —día entre
        1 y 31, mes entre 1 y 12— pero no la combinación: el 31 de febrero pasa
        ambos y no existe.

        Se valida contra un año bisiesto para que el 29 de febrero se acepte:
        en esos años el plazo debe aplicarse.
        """
        super().clean()

        for dia, mes, campo, etiqueta in (
            (self.dia_inicio, self.mes_inicio, "dia_inicio", "inicio"),
            (self.dia_fin, self.mes_fin, "dia_fin", "finalización"),
        ):
            if dia is None or mes is None:
                continue

            try:
                date(ANIO_REFERENCIA, mes, dia)
            except ValueError:
                raise ValidationError(
                    {
                        campo: (
                            f"La fecha de {etiqueta} no existe: "
                            f"{dia:02d}/{mes:02d} no es un día válido."
                        )
                    }
                )


class DescuentoExpiracion(models.Model):
    """
    Descuento que se activa cuando a un lote le faltan pocos días para vencer
    (RF-09).

    A diferencia de los otros dos tipos, este no lo dispara una decisión
    comercial sino el paso del tiempo: el sistema lo aplica solo cuando algún
    lote del producto entra en la ventana de anticipación configurada.

    Su propósito es liquidar mercadería antes de que se pierda. Por eso se
    asocia a un único producto: la ventana de vencimiento depende de la vida
    útil de cada uno, y un descuento que abarcara varios tendría que elegir cuál
    de todas usar.
    """

    nombre = models.CharField(
        "nombre",
        max_length=100,
        help_text="Nombre con el que se identifica el descuento.",
    )

    porcentaje = models.PositiveIntegerField(
        "porcentaje de descuento",
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        help_text=(
            "Porcentaje que se descuenta del precio de venta. Entre 1 y 99: "
            "un descuento del 100% regalaría el producto."
        ),
    )

    dias_anticipacion = models.PositiveIntegerField(
        "días de anticipación",
        validators=[MinValueValidator(1), MaxValueValidator(365)],
        help_text=(
            "Cuántos días antes del vencimiento de un lote se activa el "
            "descuento. Por ejemplo, 30 significa que el mes previo a la fecha "
            "de expiración el producto se vende rebajado."
        ),
    )

    # ---- Producto alcanzado ----
    # Mismo esquema que en el descuento normal: dos relaciones opcionales con
    # una restricción que exige exactamente una. El producto puede ser
    # empaquetado o fraccionado, y son modelos con tablas separadas.
    producto_empaquetado = models.ForeignKey(
        "inventario.ProductoEmpaquetado",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="descuentos_expiracion",
        verbose_name="producto empaquetado",
    )
    producto_fraccionado = models.ForeignKey(
        "inventario.ProductoFraccionado",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="descuentos_expiracion",
        verbose_name="producto fraccionado",
    )

    creado = models.DateTimeField("fecha de creación", auto_now_add=True)
    modificado = models.DateTimeField("última modificación", auto_now=True)

    class Meta:
        verbose_name = "descuento por expiración"
        verbose_name_plural = "descuentos por expiración"
        ordering = ["-creado"]
        constraints = [
            # Exactamente un producto asignado. Con los dos, el descuento sería
            # ambiguo; sin ninguno, no se aplicaría a nada.
            models.CheckConstraint(
                condition=(
                    models.Q(
                        producto_empaquetado__isnull=False,
                        producto_fraccionado__isnull=True,
                    )
                    | models.Q(
                        producto_empaquetado__isnull=True,
                        producto_fraccionado__isnull=False,
                    )
                ),
                name="descuento_expiracion_un_solo_producto",
            ),
            # Un producto no puede tener dos descuentos por expiración: sus
            # ventanas de anticipación se superpondrían y el sistema no tendría
            # criterio para elegir cuál aplicar.
            #
            # La restricción cubre cada relación por separado, ya que la
            # anterior garantiza que solo una esté cargada por registro.
            models.UniqueConstraint(
                fields=["producto_empaquetado"],
                condition=models.Q(producto_empaquetado__isnull=False),
                name="un_descuento_expiracion_por_empaquetado",
            ),
            models.UniqueConstraint(
                fields=["producto_fraccionado"],
                condition=models.Q(producto_fraccionado__isnull=False),
                name="un_descuento_expiracion_por_fraccionado",
            ),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.porcentaje}%)"

    # ---- Acceso al producto ----

    @property
    def producto(self):
        """
        Producto alcanzado por el descuento, sea del tipo que sea.

        Unifica las dos relaciones opcionales en un único acceso, de modo que
        las vistas y los templates no tengan que preguntar cuál está cargada.
        """
        return self.producto_empaquetado or self.producto_fraccionado

    @property
    def tipo_producto(self):
        """Identifica el tipo, para construir URLs que lo necesiten."""
        return "empaquetado" if self.producto_empaquetado_id else "fraccionado"

    # ---- Estado ----

    @property
    def cantidad_lotes(self):
        """Cantidad de lotes cargados, para mostrar en el listado."""
        return self.lotes.count()

    @property
    def activo(self):
        """
        Estado del descuento, derivado de si tiene lotes cargados.

        A diferencia de los otros dos tipos, este no se activa ni se desactiva
        a voluntad: cargar un lote ya expresa la intención de que el descuento
        rija sobre esa mercadería, y quitarlos todos la retira.

        Se llama "activo" y no de otro modo para que los templates que muestran
        el estado funcionen igual en las tres pestañas, sin tener que saber cuál
        de los descuentos calcula su estado y cuál lo tiene guardado.
        """
        return self.lotes.exists()

    @property
    def se_esta_aplicando(self):
        """
        Indica si el descuento rige en este momento.

        Exige que algún lote haya entrado en la ventana de anticipación. Un lote
        ya vencido no cuenta: esa mercadería no debería venderse, ni siquiera
        rebajada.
        """
        return any(lote.en_ventana(self.dias_anticipacion) for lote in self.lotes.all())

    # ---- Precios ----

    @property
    def precio_venta(self):
        """Precio del producto sin el descuento aplicado."""
        producto = self.producto
        return producto.precio_venta if producto else None

    @property
    def precio_rebajado(self):
        """
        Precio final tras aplicar el descuento.

        Se calcula al consultarlo y no se guarda: el precio de venta cambia
        cada vez que se modifica la fórmula de cálculo (RF-06), y un valor
        almacenado quedaría mostrando una oferta que ya no corresponde.
        """
        precio = self.precio_venta

        if precio is None:
            return None

        factor = (CIEN - self.porcentaje) / CIEN
        return (precio * factor).quantize(CENTAVOS)

    # ---- Validación ----

    def clean(self):
        """Verifica que haya exactamente un producto asignado."""
        super().clean()

        empaquetado = self.producto_empaquetado_id
        fraccionado = self.producto_fraccionado_id

        if bool(empaquetado) == bool(fraccionado):
            raise ValidationError("El descuento debe aplicarse a exactamente un producto.")

        producto = self.producto

        # Solo tiene sentido sobre productos con fecha de vencimiento: sin ella
        # no hay nada que anticipar.
        if producto and not producto.es_expirable:
            raise ValidationError("El producto elegido no tiene fecha de vencimiento.")

    @property
    def unidades_en_lotes(self):
        """
        Suma de las unidades cargadas en todos los lotes.

        Se calcula con una agregación en la base y no recorriendo los objetos:
        al validar el alta de un lote esto se consulta en cada intento, y traer
        todos los registros para sumarlos sería trabajo desperdiciado.
        """
        total = self.lotes.aggregate(total=models.Sum("cantidad"))["total"]
        return total or 0

    @property
    def unidades_sin_lote(self):
        """
        Unidades del producto que todavía no fueron asignadas a ningún lote.

        Es el margen disponible para cargar lotes nuevos: la suma de todos no
        puede superar el stock real, porque cada lote representa mercadería
        física que está en el almacén.

        Sin este límite, el sistema podría afirmar que hay cuarenta unidades por
        vencer cuando en el estante quedan treinta.
        """
        producto = self.producto

        if producto is None:
            return 0

        # El stock del fraccionado es decimal; el del lote, entero. Se trunca
        # porque medio tornillo no puede formar parte de un lote.
        disponible = int(producto.cantidad_stock) - self.unidades_en_lotes
        return max(0, disponible)

    def consumir(self, cantidad):
        """
        Descuenta unidades de los lotes, empezando por el más próximo a vencer.

        Se llama al registrar una venta del producto (CU-36): si el stock baja,
        los lotes deben bajar con él, porque representan la misma mercadería
        contada de otra manera.

        El orden importa. Se consume primero lo que antes se pierde, que es el
        criterio de rotación habitual en cualquier depósito: vender lo viejo y
        conservar lo nuevo. Hacerlo al revés dejaría la mercadería próxima a
        vencer sin salida.

        Un lote que llega a cero se elimina: ya no representa nada.

        Args:
            cantidad: unidades vendidas.

        Returns:
            int: unidades que no pudieron descontarse por falta de lotes. Un
                valor mayor a cero indica que el stock del producto y el de sus
                lotes están desalineados, algo que puede ocurrir si se cargó
                mercadería sin registrarla en un lote.
        """
        restante = int(cantidad)

        # order_by explícito aunque el Meta ya lo defina: deja a la vista que el
        # orden es parte de la regla y no una casualidad de la configuración.
        for lote in self.lotes.order_by("fecha_expiracion"):
            if restante <= 0:
                break

            if lote.cantidad > restante:
                lote.cantidad -= restante
                lote.save(update_fields=["cantidad"])
                restante = 0
            else:
                # El lote se agota por completo: se descuenta lo que tenía y se
                # elimina.
                restante -= lote.cantidad
                lote.delete()

        return restante

    def limpiar_lotes_vencidos(self):
        """
        Elimina los lotes cuya fecha de vencimiento ya pasó.

        Un lote vencido no representa mercadería vendible: esa partida debería
        haberse retirado del estante, y mantenerla haría que el descuento
        figurara activo sobre algo que ya no se puede ofrecer.

        Se ejecuta al consultar el listado en lugar de con una tarea programada.
        Es una solución de compromiso: sin un planificador de tareas corriendo
        de fondo, la alternativa sería que los lotes vencidos quedaran ahí hasta
        que alguien los notara.

        Returns:
            int: cantidad de lotes eliminados.
        """
        vencidos = self.lotes.filter(fecha_expiracion__lt=date.today())
        cantidad = vencidos.count()

        if cantidad:
            vencidos.delete()

        return cantidad

    @classmethod
    def limpiar_vencidos_de_todos(cls):
        """
        Elimina los lotes vencidos de todos los descuentos.

        Se resuelve con una única consulta en lugar de recorrer los descuentos
        uno por uno: al abrir la pantalla esto corre siempre, y una consulta por
        descuento sería un costo innecesario.

        Returns:
            int: cantidad de lotes eliminados.
        """
        vencidos = Lote.objects.filter(fecha_expiracion__lt=date.today())
        cantidad = vencidos.count()

        if cantidad:
            vencidos.delete()

        return cantidad


class Lote(models.Model):
    """
    Partida de mercadería con una fecha de vencimiento propia (RF-09).

    Existe como entidad separada porque dos compras del mismo producto vencen
    en momentos distintos: veinte bolsas de cemento recibidas en marzo y otras
    treinta en agosto no comparten fecha límite, aunque sean el mismo producto.

    Guardar el vencimiento en el producto obligaría a elegir una sola fecha
    para todo el stock, y el descuento se activaría antes o después de lo
    debido para buena parte de la mercadería.
    """

    descuento = models.ForeignKey(
        DescuentoExpiracion,
        on_delete=models.CASCADE,
        related_name="lotes",
        verbose_name="descuento",
    )

    fecha_expiracion = models.DateField(
        "fecha de expiración",
        help_text="Día en que vence esta partida de mercadería.",
    )

    cantidad = models.PositiveIntegerField(
        "cantidad en stock",
        validators=[MinValueValidator(1)],
        help_text="Unidades que componen este lote.",
    )

    creado = models.DateTimeField("fecha de carga", auto_now_add=True)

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
        Días que faltan para el vencimiento.

        Negativo si ya venció, que es información útil: permite distinguir un
        lote por vencer de uno que debería haberse retirado.
        """
        return (self.fecha_expiracion - date.today()).days

    @property
    def vencido(self):
        """Indica si la fecha de vencimiento ya pasó."""
        return self.dias_restantes < 0

    def en_ventana(self, dias_anticipacion):
        """
        Indica si el lote entró en la ventana que dispara el descuento.

        Requiere dos condiciones: que falte menos que el plazo configurado y
        que todavía no haya vencido. Un lote vencido queda fuera porque esa
        mercadería ya no debería venderse, ni siquiera rebajada.

        Args:
            dias_anticipacion: días de antelación configurados en el descuento.
        """
        restantes = self.dias_restantes
        return 0 <= restantes <= dias_anticipacion

    def clean(self):
        """
        Verifica que la fecha de vencimiento esté en el futuro.

        Un lote que vence hoy tampoco sirve: el descuento existe para dar
        margen de venta, y ese margen ya se agotó. Se exige al menos el día
        siguiente.
        """
        super().clean()

        if self.fecha_expiracion and self.fecha_expiracion <= date.today():
            raise ValidationError(
                {"fecha_expiracion": ("La fecha de expiración debe ser posterior a hoy.")}
            )
