"""
Modelos del módulo de Ventas — Gestión Gama.
"""

from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

CENTAVOS = Decimal("0.01")
CIEN = Decimal("100")


class Venta(models.Model):
    """
    Operación de venta registrada en el sistema (RF-11, CU-36).

    LOS DATOS SE CONGELAN AL VENDER

    Cada ítem guarda el nombre, el código, el precio y el descuento tal como
    estaban en el momento de la venta, en lugar de leerlos del producto al
    consultarla.

    Es lo que permite que un comprobante de hace seis meses siga mostrando lo
    que el cliente efectivamente pagó, aunque desde entonces el precio haya
    cambiado por una modificación de la fórmula (RF-06), el descuento se haya
    eliminado o el producto se haya dado de baja.
    """

    class Estado(models.TextChoices):
        EXITOSA = "exitosa", "Exitosa"
        ANULADA = "anulada", "Anulada"
        ANULADA_PARCIAL = "anuladaparcial", "Anulada parcial"

    class MetodoPago(models.TextChoices):
        EFECTIVO = "efectivo", "Efectivo"
        MERCADOPAGO = "mercadopago", "Mercado Pago"

    codigo = models.CharField(
        "código de venta",
        max_length=20,
        unique=True,
        editable=False,
        help_text="Identificador que figura en el comprobante del cliente.",
    )

    # No es lo mismo que una marca de creación: es el momento en que ocurrió la
    # operación comercial. Figura en el comprobante y define a qué período
    # pertenece la venta en los informes.
    fecha = models.DateTimeField("fecha y hora", default=timezone.now, editable=False)

    # PROTECT y no CASCADE: borrar un usuario no debe llevarse sus ventas por
    # delante. El historial tiene que sobrevivir al alta y baja de empleados.
    cajero = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ventas",
        verbose_name="cajero",
    )

    metodo_pago = models.CharField("método de pago", max_length=20, choices=MetodoPago.choices)

    estado = models.CharField(
        "estado",
        max_length=20,
        choices=Estado.choices,
        default=Estado.EXITOSA,
        db_index=True,
    )

    # ---- Importes ----
    #
    # Se almacenan en lugar de calcularse sumando los ítems. La suma daría lo
    # mismo hoy, pero guardarlos permite consultar el total de un período sin
    # recorrer todos los ítems de todas las ventas, que es lo que hacen los
    # informes (RF-15).
    subtotal_venta = models.DecimalField(
        "subtotal", max_digits=14, decimal_places=2, default=Decimal("0")
    )
    total_venta = models.DecimalField(
        "cobro total", max_digits=14, decimal_places=2, default=Decimal("0")
    )

    # La ganancia es lo cobrado menos lo que costó reponer la mercadería. Se
    # calcula al registrar la venta con los precios de compra de ese momento:
    # recalcularla después daría un número distinto y falso.
    #
    # Un descuento suficiente puede dejar el precio final por debajo del costo.
    # Esa situación no es una ganancia negativa sino una pérdida, y se registra
    # en el campo que corresponde.
    ganancias = models.DecimalField(
        "ganancias", max_digits=14, decimal_places=2, default=Decimal("0")
    )
    perdidas = models.DecimalField(
        "pérdidas",
        max_digits=14,
        decimal_places=2,
        default=Decimal("0"),
        help_text=(
            "Dinero que el negocio resigna: por vender bajo el costo, o por "
            "anular una venta cuyo costo ya no se recupera."
        ),
    )

    comentarios = models.TextField("comentarios", blank=True, max_length=500)
    notas_anulacion = models.TextField("notas de anulación", blank=True, max_length=500)

    class Meta:
        verbose_name = "venta"
        verbose_name_plural = "ventas"
        # Lo más reciente primero: es lo que interesa al abrir el listado.
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.codigo} — $ {self.total_venta}"

    def save(self, *args, **kwargs):
        """Genera el código de venta la primera vez que se guarda."""
        if not self.codigo:
            self.codigo = self.generar_codigo()

        super().save(*args, **kwargs)

    @classmethod
    def generar_codigo(cls):
        """
        Compone el próximo código de venta, con el formato VTA-0001.

        Se deriva del último registrado en lugar de contar las ventas
        existentes: una venta eliminada haría que el contador repitiera un
        número ya usado.
        """
        ultima = cls.objects.order_by("-id").first()

        if ultima is None:
            return "VTA-0001"

        numero = int(ultima.codigo.split("-")[1]) + 1
        return f"VTA-{numero:04d}"

    @property
    def cantidad_items(self):
        """Cantidad de renglones distintos del comprobante."""
        return self.items.count()

    @property
    def esta_anulada(self):
        return self.estado == self.Estado.ANULADA


class ItemVenta(models.Model):
    """
    Renglón del comprobante: un producto con su cantidad y su precio.

    UNA REFERENCIA Y UNA COPIA DE LOS DATOS

    La relación con el producto se conserva para poder rastrear qué se vendió,
    pero los datos que importan —nombre, código, precio— se copian acá al
    registrar la venta.

    Esa duplicación es deliberada. Si el producto se da de baja o cambia de
    precio, el comprobante debe seguir mostrando lo que el cliente pagó. Un
    informe que recalculara con los valores actuales dejaría de coincidir con el
    dinero que efectivamente entró en la caja.
    """

    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="venta",
    )

    # Una sola clave foránea: con Producto como tabla real, el ítem apunta a
    # cualquier tipo sin necesidad de dos campos opcionales.
    #
    # SET_NULL y no PROTECT: la baja de un producto es lógica, así que el
    # registro sigue existiendo. Pero si alguna vez se borrara de verdad, el
    # ítem debe sobrevivir con sus datos copiados.
    producto = models.ForeignKey(
        "inventario.Producto",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="items_venta",
        verbose_name="producto",
    )

    # ---- Copia de los datos al momento de vender ----
    nombre = models.CharField("nombre del producto", max_length=150)
    codigo_producto = models.CharField("código del producto", max_length=30)
    tipo_producto = models.CharField("tipo", max_length=20)

    cantidad = models.PositiveIntegerField("cantidad")

    precio_unitario = models.DecimalField("precio unitario", max_digits=14, decimal_places=2)
    porcentaje_descuento = models.PositiveIntegerField(
        "descuento aplicado (%)",
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(99)],
        help_text="El mayor de los descuentos vigentes al momento de vender.",
    )

    # El costo unitario permite calcular la ganancia real de la venta. Sin él,
    # habría que consultarlo del producto, que puede haber cambiado de precio de
    # compra desde entonces.
    costo_unitario = models.DecimalField(
        "costo unitario",
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
    )

    subtotal_item = models.DecimalField("subtotal", max_digits=14, decimal_places=2)
    descuento_monto = models.DecimalField(
        "monto descontado", max_digits=14, decimal_places=2, default=Decimal("0")
    )
    total_item = models.DecimalField("total del renglón", max_digits=14, decimal_places=2)

    class Meta:
        verbose_name = "ítem de venta"
        verbose_name_plural = "ítems de venta"
        ordering = ["id"]

    def __str__(self):
        return f"{self.cantidad} x {self.nombre}"

    @property
    def precio_con_descuento(self):
        """Precio unitario efectivamente cobrado, tras aplicar el descuento."""
        if not self.porcentaje_descuento:
            return self.precio_unitario

        factor = (CIEN - self.porcentaje_descuento) / CIEN
        return (self.precio_unitario * factor).quantize(CENTAVOS)

    @property
    def ganancia(self):
        """
        Ganancia del renglón: lo cobrado menos lo que costó reponerlo.

        Devuelve None si no se registró el costo, que puede ocurrir con
        productos cargados sin precio de compra.
        """
        if self.costo_unitario is None:
            return None

        return self.total_item - (self.costo_unitario * self.cantidad)
