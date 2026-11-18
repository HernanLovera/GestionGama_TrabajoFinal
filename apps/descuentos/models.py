"""
Modelo del módulo de Descuentos — Gestión Gama.

Dos tipos de descuento, con una parte común (Descuento):

- Descuento por plazo: un porcentaje que se aplica a una lista de productos
  entre un día y mes de inicio y un día y mes de finalización, todos los años,
  mientras esté activo.
- Descuento por expiración: un porcentaje que se aplica a un producto expirable
  cuando alguno de sus lotes está por vencer (a tantos días como la
  anticipación, o menos). Los lotes son del producto (inventario): el
  descuento los consulta.

Las bajas son lógicas: un descuento dado de baja se conserva para el historial.
"""

import calendar
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone

from apps.inventario.models import CENTAVOS, Producto, es_entero

CIEN = Decimal("100")


def pedir_notificacion(descuento):
    """
    Le pide a clientes que notifique la promoción del descuento a los clientes,
    porque empezó a aplicarse o suma unidades para reservar. El envío se hace
    en segundo plano, recién cuando se confirma la operación que lo pidió.
    """
    # Se importa acá y no arriba: clientes usa los modelos de descuentos para
    # armar el correo, y al revés se importarían mutuamente.
    from apps.clientes import servicios

    servicios.notificar_promocion(descuento)


def validar_fecha(dia, mes, campo_dia, campo_mes):
    """
    Controla que la fecha exista en algún año (el 29/02 existe, el 31/04 no).
    Devuelve el error en el dato que corresponde, o nada si la fecha existe.
    Si falta el día o el mes no devuelve nada: ese error lo informa Django,
    porque los dos son obligatorios.
    """
    if dia is None or mes is None:
        return {}
    if not 1 <= mes <= 12:
        return {campo_mes: "El mes debe estar entre 1 y 12."}
    # 2024 es bisiesto: así el 29/02 cuenta como una fecha que existe.
    if not 1 <= dia <= calendar.monthrange(2024, mes)[1]:
        return {campo_dia: "El día no existe en ese mes."}
    return {}


class Descuento(models.Model):
    """
    Lo común a los dos tipos de descuento: nombre, porcentaje, estado y baja.
    """

    class EstadoDescuento(models.TextChoices):
        ACTIVO = "Activo", "Activo"
        INACTIVO = "Inactivo", "Inactivo"

    nombre_desc = models.CharField("nombre", max_length=50)
    porcentaje_desc = models.IntegerField(
        "porcentaje",
        validators=[
            MinValueValidator(1, "El porcentaje debe estar entre 1 y 99."),
            MaxValueValidator(99, "El porcentaje debe estar entre 1 y 99."),
        ],
    )
    estado_desc = models.CharField(
        "estado", max_length=8, choices=EstadoDescuento.choices, default=EstadoDescuento.ACTIVO
    )
    baja = models.BooleanField("dado de baja", default=False, db_index=True)

    # Datos que deben ser números enteros, según el tipo de descuento.
    CAMPOS_ENTEROS = ("porcentaje_desc",)

    class Meta:
        verbose_name = "Descuento"
        verbose_name_plural = "Descuentos"
        # El estado también se controla en la base: Django lo guarda como
        # texto común.
        constraints = [
            models.CheckConstraint(
                condition=Q(estado_desc__in=["Activo", "Inactivo"]),
                name="descuento_estado_valido",
            ),
        ]

    def __str__(self):
        return self.nombre_desc

    def save(self, *args, **kwargs):
        """Valida siempre antes de guardar: un dato inválido nunca llega a la base."""
        self.validar()
        super().save(*args, **kwargs)

    def validar(self):
        """
        Controla todos los datos. Los enteros, antes de la validación de Django,
        que truncaría 10,5 a 10 sin avisar.
        """
        errores = {
            campo: "Debe ser un número entero."
            for campo in self.CAMPOS_ENTEROS
            if getattr(self, campo) is not None and not es_entero(getattr(self, campo))
        }
        if errores:
            raise ValidationError(errores)
        self.full_clean()

    def controlar_baja(self):
        """
        Controla que el descuento se pueda dar de baja: que no lo esté ya y que
        no esté aplicado en una reserva pendiente. Si no, lanza el error con el
        mensaje para el usuario.
        """
        from apps.ventas.servicios import descuento_en_reserva_pendiente

        if self.baja:
            raise ValidationError("El descuento está dado de baja.")
        if descuento_en_reserva_pendiente(self):
            raise ValidationError(
                "No se puede dar de baja el descuento: está aplicado en una reserva pendiente."
            )

    def dar_baja(self):
        """
        Baja lógica: el descuento se conserva para el historial. Se vuelve a
        leer bloqueado, para no pisar lo que otro usuario haya modificado ni
        dar de baja dos veces el mismo descuento.
        """
        with transaction.atomic():
            self.refresh_from_db(from_queryset=type(self).objects.select_for_update())
            self.controlar_baja()
            self.baja = True
            self.save()

    @classmethod
    def porcentaje_vigente(cls, producto, fecha):
        """
        El mayor porcentaje entre los descuentos que se le aplican al producto
        en la fecha: los descuentos por plazo vigentes que lo incluyen y su
        descuento por expiración, si en esa fecha algún lote vence dentro de la
        anticipación. 0 si no tiene ninguno.

        El descuento por expiración se evalúa con sus lotes y la fecha, sin leer
        el estado guardado: así se aplica aunque la actualización diaria del
        estado no haya corrido. A un producto dado de baja no se le aplica
        ningún descuento.
        """
        if producto.baja:
            return 0
        porcentajes = [
            descuento.porcentaje_desc
            for descuento in DescPorPlazo.objects.filter(productos=producto, baja=False)
            if descuento.aplica_en(fecha)
        ]
        porcentajes += [
            descuento.porcentaje_desc
            for descuento in DescPorExpiracion.objects.filter(producto=producto, baja=False)
            if descuento.aplica_en(fecha)
        ]
        return max(porcentajes, default=0)

    def precio_rebajado(self, producto):
        """
        El precio de venta del producto con el porcentaje de este descuento, se
        aplique o no en este momento: el precio al que se venderá mientras esté
        activo. Redondeado a centavos, la mitad sube.
        """
        precio = producto.precio_venta * (CIEN - self.porcentaje_desc) / CIEN
        return precio.quantize(CENTAVOS, rounding=ROUND_HALF_UP)

    @classmethod
    def precio_con_descuento(cls, producto, fecha):
        """
        El precio de venta del producto con el porcentaje vigente aplicado,
        redondeado a centavos con redondeo comercial: la mitad sube.
        """
        porcentaje = cls.porcentaje_vigente(producto, fecha)
        precio = producto.precio_venta * (CIEN - porcentaje) / CIEN
        return precio.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


class DescPorPlazo(Descuento):
    """
    Descuento que se aplica a sus productos entre una fecha de inicio y una de
    finalización (día y mes), todos los años, mientras esté activo. El rango
    puede cruzar el fin de año (del 01/12 al 31/01).
    """

    dia_inicio = models.PositiveSmallIntegerField("día de inicio")
    mes_inicio = models.PositiveSmallIntegerField("mes de inicio")
    dia_finalizacion = models.PositiveSmallIntegerField("día de finalización")
    mes_finalizacion = models.PositiveSmallIntegerField("mes de finalización")
    productos = models.ManyToManyField(
        "inventario.Producto", related_name="descuentos_plazo", verbose_name="productos"
    )

    class Meta:
        verbose_name = "Descuento por plazo"
        verbose_name_plural = "Descuentos por plazo"

    def clean(self):
        """Las dos fechas deben existir."""
        super().clean()
        errores = {
            **validar_fecha(self.dia_inicio, self.mes_inicio, "dia_inicio", "mes_inicio"),
            **validar_fecha(
                self.dia_finalizacion, self.mes_finalizacion, "dia_finalizacion", "mes_finalizacion"
            ),
        }
        if errores:
            raise ValidationError(errores)

    @classmethod
    def crear(
        cls,
        productos,
        nombre_desc,
        porcentaje_desc,
        dia_inicio,
        mes_inicio,
        dia_finalizacion,
        mes_finalizacion,
    ):
        """
        Alta de un descuento por plazo, activo, con los productos indicados (al
        menos uno, todos activos). Se controla todo antes de guardar: si algo no
        es válido, no se registra nada.
        """
        productos = list(productos)
        descuento = cls(
            nombre_desc=nombre_desc,
            porcentaje_desc=porcentaje_desc,
            dia_inicio=dia_inicio,
            mes_inicio=mes_inicio,
            dia_finalizacion=dia_finalizacion,
            mes_finalizacion=mes_finalizacion,
            estado_desc=cls.EstadoDescuento.ACTIVO,
        )
        descuento.validar()
        if not productos:
            raise ValidationError({"productos": "Debe agregar al menos un producto."})

        with transaction.atomic():
            # Los productos se vuelven a leer bloqueados: otro usuario pudo
            # darlos de baja después de que se leyeron.
            productos = list(
                Producto.objects.select_for_update()
                .filter(pk__in=[producto.pk for producto in productos])
                .order_by("pk")
            )
            if any(producto.baja for producto in productos):
                raise ValidationError(
                    {"productos": "No se pueden agregar productos dados de baja."}
                )
            descuento.save()
            descuento.productos.set(productos)
            if descuento.aplica_en(timezone.localdate()):
                pedir_notificacion(descuento)
        return descuento

    def modificar(self, nombre_desc, porcentaje_desc):
        """
        Modificación del nombre y el porcentaje (las fechas y los productos no se
        modifican). Devuelve el descuento. Si los datos no son válidos, no queda
        nada modificado. Se vuelve a leer bloqueado: otro usuario pudo darlo de
        baja después de que se leyó.
        """
        try:
            with transaction.atomic():
                self.refresh_from_db(from_queryset=DescPorPlazo.objects.select_for_update())
                if self.baja:
                    raise ValidationError("El descuento está dado de baja.")
                self.nombre_desc, self.porcentaje_desc = nombre_desc, porcentaje_desc
                self.save()
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def activar(self):
        """
        Pasa un descuento inactivo a activo. Devuelve el descuento. Se vuelve a
        leer bloqueado: otro usuario pudo darlo de baja después de que se leyó.
        """
        with transaction.atomic():
            self.refresh_from_db(from_queryset=DescPorPlazo.objects.select_for_update())
            if self.baja:
                raise ValidationError("El descuento está dado de baja.")
            if self.estado_desc == self.EstadoDescuento.ACTIVO:
                raise ValidationError("El descuento ya está activo.")
            self.estado_desc = self.EstadoDescuento.ACTIVO
            self.save()
            if self.aplica_en(timezone.localdate()):
                pedir_notificacion(self)
        return self

    def desactivar(self):
        """
        Pasa un descuento activo a inactivo. Devuelve el descuento. Se vuelve a
        leer bloqueado: otro usuario pudo darlo de baja después de que se leyó.
        """
        from apps.ventas.servicios import descuento_en_reserva_pendiente

        with transaction.atomic():
            self.refresh_from_db(from_queryset=DescPorPlazo.objects.select_for_update())
            if self.baja:
                raise ValidationError("El descuento está dado de baja.")
            if self.estado_desc == self.EstadoDescuento.INACTIVO:
                raise ValidationError("El descuento ya está inactivo.")
            if descuento_en_reserva_pendiente(self):
                raise ValidationError(
                    "No se puede desactivar el descuento: está aplicado en una reserva pendiente."
                )
            self.estado_desc = self.EstadoDescuento.INACTIVO
            self.save()
        return self

    def aplica_en(self, fecha):
        """
        Indica si el descuento se aplica en la fecha: está activo, no está dado
        de baja y la fecha cae dentro del rango (con los dos extremos), en
        cualquier año.
        """
        if self.baja or self.estado_desc != self.EstadoDescuento.ACTIVO:
            return False
        inicio = (self.mes_inicio, self.dia_inicio)
        fin = (self.mes_finalizacion, self.dia_finalizacion)
        dia = (fecha.month, fecha.day)
        if inicio <= fin:
            return inicio <= dia <= fin
        return dia >= inicio or dia <= fin  # el rango cruza el fin de año


class DescPorExpiracion(Descuento):
    """
    Descuento de un producto expirable que se aplica cuando alguno de sus lotes
    vence en tantos días como la anticipación, o menos. Un producto tiene un
    solo descuento por expiración sin dar de baja.

    El estado ("Activo" o "Inactivo") no lo elige el usuario: se calcula a partir
    de los lotes y se actualiza cada vez que cambian los lotes o la anticipación.
    """

    producto = models.ForeignKey(
        "inventario.Producto",
        on_delete=models.PROTECT,
        related_name="descuentos_expiracion",
        verbose_name="producto",
    )
    dias_anticipacion = models.PositiveSmallIntegerField(
        "días de anticipación",
        validators=[
            MinValueValidator(2, "Los días de anticipación deben ser 2 o más."),
            MaxValueValidator(4380, "Los días de anticipación no pueden superar 4.380."),
        ],
    )

    CAMPOS_ENTEROS = ("porcentaje_desc", "dias_anticipacion")

    class Meta:
        verbose_name = "Descuento por expiración"
        verbose_name_plural = "Descuentos por expiración"

    def clean(self):
        """
        El producto debe estar activo, ser expirable y no tener otro descuento
        vigente. La unicidad se controla acá y no con una restricción de la base:
        la condición (no dado de baja) está en la tabla de Descuento. Un
        descuento dado de baja no se controla contra su producto: queda para el
        historial, y se da de baja justamente cuando el producto deja de estar
        activo.
        """
        super().clean()
        if self.producto_id is None or self.baja:
            return
        if self.producto.baja or not self.producto.es_expirable:
            raise ValidationError({"producto": "El producto debe estar activo y ser expirable."})
        otros = DescPorExpiracion.objects.filter(producto_id=self.producto_id, baja=False)
        if otros.exclude(pk=self.pk).exists():
            raise ValidationError({"producto": "El producto ya tiene un descuento por expiración."})

    @classmethod
    def crear(cls, nombre_desc, porcentaje_desc, dias_anticipacion, producto):
        """
        Alta de un descuento por expiración para el producto. Nace conociendo
        los lotes que el producto ya tiene: si alguno vence dentro de la
        anticipación, queda activo y se pide la notificación de la promoción; si
        no, queda inactivo hasta que tenga un lote por vencer.
        """
        fecha = timezone.localdate()
        descuento = cls(
            nombre_desc=nombre_desc,
            porcentaje_desc=porcentaje_desc,
            dias_anticipacion=dias_anticipacion,
            producto=producto,
            estado_desc=cls.EstadoDescuento.INACTIVO,
        )
        with transaction.atomic():
            descuento.save()
            descuento.actualizar_estado(fecha)
            descuento.pedir_notificacion_si_suma({}, fecha)
        return descuento

    def modificar(self, nombre_desc, porcentaje_desc, dias_anticipacion, fecha=None):
        """
        Modificación del nombre, el porcentaje y los días de anticipación; el
        estado se actualiza con la nueva anticipación. Devuelve el descuento. Si
        los datos no son válidos, no queda nada modificado. Se vuelve a leer
        bloqueado: otro usuario pudo darlo de baja después de que se leyó.
        """
        fecha = fecha or timezone.localdate()
        try:
            with transaction.atomic():
                self.refresh_from_db(from_queryset=DescPorExpiracion.objects.select_for_update())
                if self.baja:
                    raise ValidationError("El descuento está dado de baja.")
                antes = self.lotes_en_anticipacion(fecha)
                self.nombre_desc = nombre_desc
                self.porcentaje_desc = porcentaje_desc
                self.dias_anticipacion = dias_anticipacion
                self.save()
                self.actualizar_estado(fecha)
                self.pedir_notificacion_si_suma(antes, fecha)
                # Con otra anticipación, un lote reservado puede quedar afuera.
                cancelar_reservas_obsoletas(fecha)
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def aplica_en(self, fecha):
        """
        Indica si en la fecha algún lote vence en tantos días como la
        anticipación, o menos. Un lote vence al terminar el día de su fecha: ese
        día todavía cuenta, y uno de fecha anterior ya no, aunque todavía no se
        haya eliminado.
        """
        if self.baja:
            return False
        return bool(self.lotes_en_anticipacion(fecha))

    def lotes_en_anticipacion(self, fecha):
        """
        Los lotes del producto que en la fecha vencen en tantos días como la
        anticipación, o menos, como {fecha de vencimiento: unidades}. La fecha
        identifica al lote dentro del producto.
        """
        return {
            lote.fecha_expiracion: lote.cant_unidades
            for lote in self.producto.lotes.all()
            if 0 <= (lote.fecha_expiracion - fecha).days <= self.dias_anticipacion
        }

    def pedir_notificacion_si_suma(self, antes, fecha):
        """
        Pide la notificación de la promoción si en la fecha hay dentro de la
        anticipación un lote que antes no estaba, o más unidades de uno que ya
        estaba: son más unidades para reservar. Recibe los lotes que estaban
        dentro de la anticipación antes del cambio.
        """
        despues = self.lotes_en_anticipacion(fecha)
        if any(unidades > antes.get(vencimiento, 0) for vencimiento, unidades in despues.items()):
            pedir_notificacion(self)

    def actualizar_estado(self, fecha=None):
        """Recalcula el estado con los lotes y la fecha (por defecto, hoy)."""
        fecha = fecha or timezone.localdate()
        activo = self.aplica_en(fecha)
        self.estado_desc = self.EstadoDescuento.ACTIVO if activo else self.EstadoDescuento.INACTIVO
        self.save()


def cancelar_reservas_obsoletas(fecha=None):
    """
    Pide a ventas que cancele las reservas que dejaron de tener su descuento
    vigente (un lote que ya no existe o quedó fuera de la anticipación).
    """
    from apps.ventas.servicios import cancelar_reservas_obsoletas as cancelar

    return cancelar(fecha)
