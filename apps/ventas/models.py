"""
Modelos del módulo de Ventas — Gestión Gama.

La venta y la reserva, cada una con sus items, y el historial de los
descuentos aplicados en las ventas. Los items y el historial copian los
datos del producto y del descuento tal como estaban en ese momento: si después
cambian, lo registrado no cambia.

Las reglas de los valores se controlan dos veces: en la validación del modelo,
que informa el error en el dato que corresponde, y en la base, que rechaza el
dato aunque se guarde sin validar.
"""

import uuid
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import connection, models, transaction
from django.db.models import F, Q
from django.db.models.functions import Round
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion
from apps.descuentos.servicios import repartir_en_descuentos
from apps.inventario.models import CENTAVOS, CERO, Producto

NO_NEGATIVO = MinValueValidator(CERO, "El importe no puede ser negativo.")
CANTIDAD_POSITIVA = MinValueValidator(CENTAVOS, "La cantidad debe ser mayor a 0.")


def importe(nombre):
    """Un importe de dos decimales, 0 o más."""
    return models.DecimalField(nombre, max_digits=10, decimal_places=2, validators=[NO_NEGATIVO])


def siguiente_codigo(modelo, prefijo):
    """
    Devuelve el código que le corresponde al próximo registro de la tabla: el
    más alto que existe + 1, con el prefijo y ocho dígitos (VTA-00000001).

    Se llama dentro de la transacción que guarda el registro. Antes de leer el
    código más alto toma un bloqueo de PostgreSQL identificado por el prefijo:
    si otro registro de la misma tabla se está guardando al mismo tiempo, espera
    a que termine, y así los dos no toman el mismo número. A diferencia de
    bloquear la fila del código más alto, funciona también con la tabla vacía.
    El bloqueo se libera solo al terminar la transacción.

    Se toma el código más alto, no el del registro más reciente: dos registros
    pueden tener la misma fecha y hora.
    """
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", [prefijo])

    campo = f"cod_{modelo._meta.model_name}"
    ultimo = modelo.objects.order_by(f"-{campo}").values_list(campo, flat=True).first()
    numero = int(ultimo.split("-")[1]) + 1 if ultimo else 1
    return f"{prefijo}-{numero:08d}"


# ############################################################################
# RESERVA
# ############################################################################


class Reserva(models.Model):
    """
    Pedido de productos de un cliente, pendiente hasta que se confirma (y genera
    una venta) o se anula. No aparta unidades: el stock se controla al
    confirmarla.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        CONFIRMADA = "Confirmada", "Confirmada"
        ANULADA = "Anulada", "Anulada"

    cod_reserva = models.CharField(
        "código",
        max_length=30,
        unique=True,
        validators=[RegexValidator(r"\ARVA-[0-9]{8}\Z", "El código debe ser RVA- y ocho dígitos.")],
    )
    cliente = models.ForeignKey(
        "clientes.Cliente",
        on_delete=models.PROTECT,
        related_name="reservas",
        verbose_name="cliente",
    )
    precio_total = importe("precio total")
    fecha_hora = models.DateTimeField("fecha y hora")
    estado = models.CharField("estado", max_length=20, choices=Estado.choices)

    class Meta:
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"
        constraints = [
            models.CheckConstraint(
                condition=Q(estado__in=["Pendiente", "Confirmada", "Anulada"]),
                name="reserva_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(precio_total__gte=0),
                name="reserva_precio_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(cod_reserva__regex=r"^RVA-[0-9]{8}$"),
                name="reserva_codigo_con_formato",
            ),
        ]

    def __str__(self):
        return self.cod_reserva


# ############################################################################
# VENTA
# ############################################################################


class Venta(models.Model):
    """
    Venta registrada. Se guarda recién cuando se confirma el pago, por eso solo
    puede estar "Exitosa" o "Anulada".
    """

    class Estado(models.TextChoices):
        EXITOSA = "Exitosa", "Exitosa"
        ANULADA = "Anulada", "Anulada"

    class MetodoPago(models.TextChoices):
        MERCADO_PAGO = "Mercado Pago", "Mercado Pago"
        EFECTIVO = "Efectivo", "Efectivo"

    class RazonAnulacion(models.TextChoices):
        DEVOLUCION = "Devolución", "Devolución"
        MERCADERIA_DEFECTUOSA = "Mercadería defectuosa", "Mercadería defectuosa"
        OTRO = "Otro", "Otro"

    cod_venta = models.CharField(
        "código",
        max_length=30,
        unique=True,
        validators=[RegexValidator(r"\AVTA-[0-9]{8}\Z", "El código debe ser VTA- y ocho dígitos.")],
    )
    cliente = models.ForeignKey(
        "clientes.Cliente",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="ventas",
        verbose_name="cliente",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ventas",
        verbose_name="cajero",
    )
    reserva = models.OneToOneField(
        Reserva,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="venta",
        verbose_name="reserva",
    )
    subtotal = importe("subtotal")
    descuento_total = importe("descuento total")
    precio_total = importe("precio total")
    fecha_hora = models.DateTimeField("fecha y hora")
    metodo_de_pago = models.CharField("método de pago", max_length=20, choices=MetodoPago.choices)
    ganancia = importe("ganancia")
    perdida = importe("pérdida")
    # Clave de idempotencia del cobro: si la confirmación del mismo cobro llega
    # dos veces (por ejemplo, un doble clic), la venta se registra una sola vez.
    clave_cobro = models.UUIDField("clave de cobro", default=uuid.uuid4, unique=True)
    estado = models.CharField("estado", max_length=20, choices=Estado.choices)
    # Los textos opcionales admiten nulo, como en el modelo relacional: la
    # restricción de la razón y las notas se apoya en que estén vacíos.
    comentario = models.CharField(  # noqa: DJ001
        "comentario", max_length=200, null=True, blank=True
    )
    notas_anulacion = models.CharField(  # noqa: DJ001
        "notas de la anulación", max_length=200, null=True, blank=True
    )
    razon_anulacion = models.CharField(  # noqa: DJ001
        "razón de la anulación",
        max_length=30,
        choices=RazonAnulacion.choices,
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Venta"
        verbose_name_plural = "Ventas"
        constraints = [
            # Las opciones también se controlan en la base: Django guarda
            # estos atributos como texto común.
            models.CheckConstraint(
                condition=Q(metodo_de_pago__in=["Mercado Pago", "Efectivo"]),
                name="venta_metodo_de_pago_valido",
            ),
            models.CheckConstraint(
                condition=Q(estado__in=["Exitosa", "Anulada"]),
                name="venta_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(razon_anulacion__isnull=True)
                | Q(razon_anulacion__in=["Devolución", "Mercadería defectuosa", "Otro"]),
                name="venta_razon_valida",
            ),
            models.CheckConstraint(
                condition=Q(
                    subtotal__gte=0,
                    descuento_total__gte=0,
                    precio_total__gte=0,
                    ganancia__gte=0,
                    perdida__gte=0,
                ),
                name="venta_importes_no_negativos",
            ),
            # La razón existe solo en una venta anulada, y en ella es
            # obligatoria; las notas solo pueden estar en una venta anulada.
            # Que la razón no esté vacía lo controla la restricción de sus
            # opciones.
            models.CheckConstraint(
                condition=Q(estado="Anulada", razon_anulacion__isnull=False)
                | Q(razon_anulacion__isnull=True, notas_anulacion__isnull=True)
                & ~Q(estado="Anulada"),
                name="venta_razon_y_notas_segun_estado",
            ),
            models.CheckConstraint(
                condition=Q(precio_total=F("subtotal") - F("descuento_total")),
                name="venta_total_igual_a_subtotal_menos_descuento",
            ),
            # Ganancia o pérdida, nunca las dos. Una venta anulada no tiene
            # ganancia, y una anulada por devolución tampoco tiene pérdida.
            models.CheckConstraint(
                condition=Q(ganancia=0) | Q(perdida=0),
                name="venta_ganancia_o_perdida",
            ),
            models.CheckConstraint(
                condition=~Q(estado="Anulada") | Q(ganancia=0),
                name="venta_anulada_sin_ganancia",
            ),
            models.CheckConstraint(
                condition=~Q(razon_anulacion="Devolución") | Q(perdida=0),
                name="venta_devolucion_sin_perdida",
            ),
            models.CheckConstraint(
                condition=Q(cod_venta__regex=r"^VTA-[0-9]{8}$"),
                name="venta_codigo_con_formato",
            ),
        ]

    def __str__(self):
        return self.cod_venta

    @classmethod
    def armar(cls, cargas, fecha=None):
        """
        Arma la venta con lo cargado, sin guardar nada, para mostrarla.

        Recibe lo cargado como pares (código del producto, cantidad), en el orden
        de carga, y la fecha de los descuentos (por defecto, hoy). Un código
        cargado más de una vez suma sus cantidades en el lugar de la primera
        carga.

        Antes de controlar el stock elimina los lotes vencidos de los productos
        cargados, como la tarea diaria (puede no haber corrido): esas unidades no
        se venden. Después controla cada producto: que esté activo, que tenga
        precio de venta, que cada cantidad sea mayor a 0 y válida para el
        producto (con hasta dos decimales solo en un fraccionado por peso) y que
        el total no supere el stock. Informa todos los errores juntos, cada uno
        en el código de su producto.

        Devuelve la venta con su subtotal, su descuento total y su total, y la
        lista de sus items, ninguno guardado: en el orden de carga y, dentro de
        un producto, primero el de mayor porcentaje.
        """
        fecha = fecha or timezone.localdate()
        por_codigo = {}
        for codigo, cantidad in cargas:
            por_codigo.setdefault(codigo, []).append(Decimal(cantidad))
        if not por_codigo:
            raise ValidationError({"productos": "La venta debe tener al menos un producto."})

        for descuento in DescPorExpiracion.objects.filter(
            producto__cod_producto__in=por_codigo, baja=False
        ):
            descuento.quitar_lotes_vencidos(fecha)
        productos = {
            producto.cod_producto: producto
            for producto in Producto.objects.filter(cod_producto__in=por_codigo, baja=False)
        }

        errores = {}
        for codigo, cantidades in por_codigo.items():
            producto = productos.get(codigo)
            if producto is None:
                errores[codigo] = "El producto no fue encontrado."
                continue
            por_peso = producto.tipo_medicion == Producto.TipoMedicion.PESO
            if not producto.precio_venta:
                errores[codigo] = "El producto no tiene precio de venta."
            elif any(cantidad <= 0 for cantidad in cantidades):
                errores[codigo] = "La cantidad debe ser mayor a 0."
            elif not (producto.es_fraccionado and por_peso) and any(c % 1 for c in cantidades):
                errores[codigo] = "La cantidad de este producto debe ser entera."
            elif any(cantidad != cantidad.quantize(CENTAVOS) for cantidad in cantidades):
                errores[codigo] = "La cantidad admite hasta dos decimales."
            elif sum(cantidades) > producto.cant_stock:
                errores[codigo] = f"No hay stock suficiente: hay {producto.cant_stock_texto}."
        if errores:
            raise ValidationError(errores)

        items = []
        for codigo, cantidades in por_codigo.items():
            producto = productos[codigo]
            for descuento, cantidad in repartir_en_descuentos(producto, sum(cantidades), fecha):
                porcentaje = descuento.porcentaje_desc if descuento else 0
                sub_total = (producto.precio_venta * cantidad).quantize(
                    CENTAVOS, rounding=ROUND_HALF_UP
                )
                monto = (sub_total * porcentaje / 100).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
                items.append(
                    ItemVenta(
                        producto=producto,
                        descuento=descuento,
                        cantidad=cantidad,
                        precio_unit=producto.precio_venta,
                        porcentaje_desc=porcentaje,
                        sub_total=sub_total,
                        descuento_monto=monto,
                        precio_total=sub_total - monto,
                        nombre_producto=producto.nombre,
                        cod_producto=producto.cod_producto,
                        tipo_producto=producto.tipo_producto,
                    )
                )

        subtotal = sum((item.sub_total for item in items), CERO)
        descuento_total = sum((item.descuento_monto for item in items), CERO)
        venta = cls(
            subtotal=subtotal,
            descuento_total=descuento_total,
            precio_total=subtotal - descuento_total,
        )
        return venta, items

    @classmethod
    def registrar(
        cls, usuario, items, metodo_de_pago, comentario, fecha_hora=None, clave_cobro=None
    ):
        """
        Registra la venta que se le mostró al usuario, una vez confirmado el cobro.

        Recibe el cajero, los items que devolvió armar() y que se mostraron, el
        método de pago, el comentario (opcional; vacío se guarda nulo) y la fecha
        y hora (por defecto, ahora). El método de pago y el comentario los
        controla la validación del modelo, antes de guardar la venta.

        La clave de cobro identifica el cobro confirmado: si ya hay una venta
        con esa clave, no se registra otra y se devuelve esa venta. Sin clave,
        se genera una nueva.

        Todo ocurre en una transacción. Bloquea los productos, para que nadie
        cambie su stock ni su precio mientras tanto, y vuelve a armar la venta
        con lo que hay en la base en ese momento. Si algún control falla, informa
        ese error; si la venta armada no es igual a la mostrada (los mismos items,
        con los mismos datos, en el mismo orden), la rechaza con el código
        "venta_cambiada", para que se muestre de nuevo. Si coinciden, guarda la
        venta y sus items, registra el historial de descuentos, descuenta el
        stock (inventario descuenta los lotes desde el que vence primero e
        inicia la reposición si corresponde) y calcula la ganancia o la
        pérdida. Si algo falla, no queda nada modificado.

        Devuelve la venta registrada.
        """
        fecha_hora = fecha_hora or timezone.now()
        comentario = comentario or None

        cargas = {}
        for item in items:
            cargas[item.cod_producto] = cargas.get(item.cod_producto, CERO) + item.cantidad

        campos = (
            "producto_id",
            "descuento_id",
            "nombre_producto",
            "cod_producto",
            "tipo_producto",
            "cantidad",
            "precio_unit",
            "porcentaje_desc",
            "sub_total",
            "descuento_monto",
            "precio_total",
        )
        with transaction.atomic():
            # Ordenados, para que dos ventas con los mismos productos los
            # bloqueen en el mismo orden y no se esperen entre sí para siempre.
            list(
                Producto.objects.select_for_update().filter(cod_producto__in=cargas).order_by("pk")
            )
            # Después del bloqueo: si el mismo cobro llega dos veces a la vez, el
            # segundo espera aquí al primero y encuentra la venta ya registrada.
            if clave_cobro is not None:
                registrada = cls.objects.filter(clave_cobro=clave_cobro).first()
                if registrada is not None:
                    return registrada

            venta, nuevos = cls.armar(list(cargas.items()), timezone.localdate(fecha_hora))
            mostrados = [tuple(getattr(item, campo) for campo in campos) for item in items]
            if [tuple(getattr(item, campo) for campo in campos) for item in nuevos] != mostrados:
                raise ValidationError(
                    "La venta cambió desde que se mostró: revísela y confírmela de nuevo.",
                    code="venta_cambiada",
                )

            # El costo se suma sin redondear y se redondea una sola vez, al final.
            costo = CERO
            for item in nuevos:
                producto = item.producto.obtener_inst_hija
                paquete = producto.producto_origen if producto.es_fraccionado else producto
                por_unidad = paquete.precio_compra
                if producto.es_fraccionado:
                    por_unidad = paquete.precio_compra / paquete.cant_paquete
                costo += por_unidad * item.cantidad
            diferencia = venta.precio_total - costo.quantize(CENTAVOS, rounding=ROUND_HALF_UP)

            venta.cod_venta = siguiente_codigo(cls, "VTA")
            venta.clave_cobro = clave_cobro or uuid.uuid4()
            venta.usuario = usuario
            venta.fecha_hora = fecha_hora
            venta.metodo_de_pago = metodo_de_pago
            venta.comentario = comentario
            venta.estado = cls.Estado.EXITOSA
            venta.ganancia = max(diferencia, CERO)
            venta.perdida = max(-diferencia, CERO)
            venta.full_clean()
            venta.save()
            for item in nuevos:
                item.venta = venta
                item.full_clean()
                item.save()
            HistorialDescuento.registrar_entrada_desc(venta, nuevos)

            for codigo, cantidad in cargas.items():
                producto = Producto.objects.get(cod_producto=codigo).obtener_inst_hija
                producto.cant_stock -= cantidad
                producto.save()
        return venta

    def anular(self, razon_anulacion, notas_anulacion, fecha=None):
        """
        Anula la venta. Recibe la razón, las notas (opcionales; vacías se
        guardan nulas) y el día de la anulación (por defecto, hoy).

        Solo se anula una venta "Exitosa", hasta el día hábil 30 inclusive
        contando desde el día siguiente a la venta (son hábiles de lunes a
        sábado). Con "Devolución", la ganancia y la pérdida quedan en 0; con
        otra razón, la ganancia queda en 0 y la pérdida pasa a ser el costo de
        la mercadería (total − ganancia + pérdida anterior). El stock, los
        items y el historial de descuentos no cambian.

        La venta queda bloqueada hasta el final y se vuelve a leer de la base:
        si otro usuario la está anulando, espera y ve lo que dejó. Si algo no
        es válido, la venta no cambia. Devuelve la venta anulada.
        """
        fecha = fecha or timezone.localdate()
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.estado == self.Estado.ANULADA:
                    raise ValidationError("La venta ya está anulada.")

                limite = timezone.localdate(self.fecha_hora)
                habiles = 0
                while habiles < 30:
                    limite += timedelta(days=1)
                    if limite.weekday() != 6:  # el domingo no es hábil
                        habiles += 1
                if fecha > limite:
                    raise ValidationError("El plazo de anulación se encuentra vencido.")

                self.estado = self.Estado.ANULADA
                self.razon_anulacion = razon_anulacion
                self.notas_anulacion = notas_anulacion or None
                if razon_anulacion == self.RazonAnulacion.DEVOLUCION:
                    self.perdida = CERO
                else:
                    self.perdida = self.precio_total - self.ganancia + self.perdida
                self.ganancia = CERO
                self.full_clean()
                self.save()
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def clean(self):
        """
        La razón y las notas de la anulación según el estado, el total y la
        ganancia y la pérdida.
        """
        errores = {}
        if self.estado == self.Estado.ANULADA:
            if not self.razon_anulacion:
                errores["razon_anulacion"] = "Seleccione la razón de la anulación."
        else:
            if self.razon_anulacion:
                errores["razon_anulacion"] = "Solo una venta anulada tiene razón de anulación."
            if self.notas_anulacion:
                errores["notas_anulacion"] = "Solo una venta anulada tiene notas de anulación."

        importes = (self.subtotal, self.descuento_total, self.precio_total)
        if None not in importes and self.precio_total != self.subtotal - self.descuento_total:
            errores["precio_total"] = "El total debe ser el subtotal menos el descuento."

        if self.ganancia and self.perdida:
            errores["perdida"] = "Una venta no puede tener ganancia y pérdida a la vez."
        if self.estado == self.Estado.ANULADA and self.ganancia:
            errores["ganancia"] = "Una venta anulada no tiene ganancia."
        if self.razon_anulacion == self.RazonAnulacion.DEVOLUCION and self.perdida:
            errores["perdida"] = "Una venta anulada por devolución no tiene pérdida."
        if errores:
            raise ValidationError(errores)


# ############################################################################
# ITEMS
# ############################################################################


class ItemReserva(models.Model):
    """
    Item de una reserva: la copia de los datos del producto, el descuento
    aplicado y los importes. Sin descuento, no tiene descuento asociado y lleva
    porcentaje y monto del descuento en 0, para que las cuentas no necesiten
    casos especiales.
    """

    reserva = models.ForeignKey(
        Reserva, on_delete=models.CASCADE, related_name="items", verbose_name="reserva"
    )
    producto = models.ForeignKey(
        "inventario.Producto", on_delete=models.PROTECT, verbose_name="producto"
    )
    descuento = models.ForeignKey(
        "descuentos.Descuento",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name="descuento",
    )
    cantidad = models.DecimalField(
        "cantidad", max_digits=8, decimal_places=2, validators=[CANTIDAD_POSITIVA]
    )
    precio_unit = importe("precio unitario")
    porcentaje_desc = models.IntegerField(
        "porcentaje de descuento",
        validators=[
            MinValueValidator(0, "El porcentaje no puede ser negativo."),
            MaxValueValidator(99, "El porcentaje no puede ser mayor a 99."),
        ],
    )
    sub_total = importe("subtotal")
    descuento_monto = importe("monto del descuento")
    precio_total = importe("precio total")
    nombre_producto = models.CharField("nombre del producto", max_length=100)
    cod_producto = models.CharField("código del producto", max_length=20)
    tipo_producto = models.CharField(
        "tipo de producto", max_length=20, choices=Producto.TipoProducto.choices
    )

    class Meta:
        verbose_name = "Item de reserva"
        verbose_name_plural = "Items de reserva"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_producto__in=Producto.TipoProducto.values),
                name="itemreserva_tipo_producto_valido",
            ),
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="itemreserva_cantidad_positiva",
            ),
            # Sin descuento, porcentaje 0; con descuento, de 1 a 99.
            models.CheckConstraint(
                condition=Q(descuento__isnull=True, porcentaje_desc=0)
                | Q(descuento__isnull=False, porcentaje_desc__gte=1, porcentaje_desc__lte=99),
                name="itemreserva_porcentaje_segun_descuento",
            ),
            models.CheckConstraint(
                condition=Q(
                    precio_unit__gte=0,
                    sub_total__gte=0,
                    descuento_monto__gte=0,
                    precio_total__gte=0,
                ),
                name="itemreserva_importes_no_negativos",
            ),
            # Los importes cuadran. ROUND de PostgreSQL redondea hacia arriba en
            # el medio los importes positivos, como la validación.
            models.CheckConstraint(
                condition=Q(sub_total=Round(F("precio_unit") * F("cantidad"), 2)),
                name="itemreserva_subtotal_igual_a_precio_por_cantidad",
            ),
            models.CheckConstraint(
                condition=Q(descuento_monto=Round(F("sub_total") * F("porcentaje_desc") / 100, 2)),
                name="itemreserva_monto_igual_a_porcentaje_del_subtotal",
            ),
            models.CheckConstraint(
                condition=Q(precio_total=F("sub_total") - F("descuento_monto")),
                name="itemreserva_total_igual_a_subtotal_menos_monto",
            ),
        ]

    def __str__(self):
        return f"{self.cod_producto} × {self.cantidad}"

    def clean(self):
        """
        La cantidad lleva decimales solo si el producto es fraccionado y se mide
        por peso; en cualquier otro caso es entera (un empaquetado por peso se
        vende en paquetes enteros). Sin descuento el porcentaje es 0, y con
        descuento no lo es. Los importes cuadran: subtotal = precio × cantidad
        y monto = subtotal × porcentaje / 100, los dos redondeados a dos
        decimales hacia arriba en el medio, y total = subtotal − monto.
        """
        errores = {}
        if self.cantidad is not None and self.producto_id is not None:
            por_peso = self.producto.tipo_medicion == Producto.TipoMedicion.PESO
            if not (self.producto.es_fraccionado and por_peso) and self.cantidad % 1:
                errores["cantidad"] = "La cantidad de este producto debe ser entera."

        if self.descuento_id is None and self.porcentaje_desc:
            errores["porcentaje_desc"] = "Un item sin descuento tiene porcentaje 0."
        if self.descuento_id is not None and self.porcentaje_desc == 0:
            errores["porcentaje_desc"] = "Un item con descuento no tiene porcentaje 0."

        if None not in (self.precio_unit, self.cantidad, self.sub_total):
            subtotal = (self.precio_unit * self.cantidad).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
            if self.sub_total != subtotal:
                errores["sub_total"] = "El subtotal debe ser el precio por la cantidad."
        if None not in (self.sub_total, self.porcentaje_desc, self.descuento_monto):
            monto = (self.sub_total * self.porcentaje_desc / 100).quantize(
                CENTAVOS, rounding=ROUND_HALF_UP
            )
            if self.descuento_monto != monto:
                errores["descuento_monto"] = "El monto debe ser el porcentaje del subtotal."
        if None not in (self.sub_total, self.descuento_monto, self.precio_total):
            if self.precio_total != self.sub_total - self.descuento_monto:
                errores["precio_total"] = "El total debe ser el subtotal menos el descuento."
        if errores:
            raise ValidationError(errores)


class ItemVenta(models.Model):
    """
    Item de una venta: la copia de los datos del producto, el descuento
    aplicado y los importes. Sin descuento, no tiene descuento asociado y lleva
    porcentaje y monto del descuento en 0. Si la venta viene de una reserva,
    apunta al item de la reserva.
    """

    venta = models.ForeignKey(
        Venta, on_delete=models.CASCADE, related_name="items", verbose_name="venta"
    )
    item_reserva = models.OneToOneField(
        ItemReserva,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="item_venta",
        verbose_name="item de la reserva",
    )
    producto = models.ForeignKey(
        "inventario.Producto", on_delete=models.PROTECT, verbose_name="producto"
    )
    descuento = models.ForeignKey(
        "descuentos.Descuento",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name="descuento",
    )
    cantidad = models.DecimalField(
        "cantidad", max_digits=8, decimal_places=2, validators=[CANTIDAD_POSITIVA]
    )
    precio_unit = importe("precio unitario")
    porcentaje_desc = models.IntegerField(
        "porcentaje de descuento",
        validators=[
            MinValueValidator(0, "El porcentaje no puede ser negativo."),
            MaxValueValidator(99, "El porcentaje no puede ser mayor a 99."),
        ],
    )
    sub_total = importe("subtotal")
    descuento_monto = importe("monto del descuento")
    precio_total = importe("precio total")
    nombre_producto = models.CharField("nombre del producto", max_length=100)
    cod_producto = models.CharField("código del producto", max_length=20)
    tipo_producto = models.CharField(
        "tipo de producto", max_length=20, choices=Producto.TipoProducto.choices
    )

    class Meta:
        verbose_name = "Item de venta"
        verbose_name_plural = "Items de venta"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_producto__in=Producto.TipoProducto.values),
                name="itemventa_tipo_producto_valido",
            ),
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="itemventa_cantidad_positiva",
            ),
            # Sin descuento, porcentaje 0; con descuento, de 1 a 99.
            models.CheckConstraint(
                condition=Q(descuento__isnull=True, porcentaje_desc=0)
                | Q(descuento__isnull=False, porcentaje_desc__gte=1, porcentaje_desc__lte=99),
                name="itemventa_porcentaje_segun_descuento",
            ),
            models.CheckConstraint(
                condition=Q(
                    precio_unit__gte=0,
                    sub_total__gte=0,
                    descuento_monto__gte=0,
                    precio_total__gte=0,
                ),
                name="itemventa_importes_no_negativos",
            ),
            # Los importes cuadran. ROUND de PostgreSQL redondea hacia arriba en
            # el medio los importes positivos, como la validación.
            models.CheckConstraint(
                condition=Q(sub_total=Round(F("precio_unit") * F("cantidad"), 2)),
                name="itemventa_subtotal_igual_a_precio_por_cantidad",
            ),
            models.CheckConstraint(
                condition=Q(descuento_monto=Round(F("sub_total") * F("porcentaje_desc") / 100, 2)),
                name="itemventa_monto_igual_a_porcentaje_del_subtotal",
            ),
            models.CheckConstraint(
                condition=Q(precio_total=F("sub_total") - F("descuento_monto")),
                name="itemventa_total_igual_a_subtotal_menos_monto",
            ),
        ]

    def __str__(self):
        return f"{self.cod_producto} × {self.cantidad}"

    def clean(self):
        """
        La cantidad lleva decimales solo si el producto es fraccionado y se mide
        por peso; en cualquier otro caso es entera (un empaquetado por peso se
        vende en paquetes enteros). Sin descuento el porcentaje es 0, y con
        descuento no lo es. Los importes cuadran: subtotal = precio × cantidad
        y monto = subtotal × porcentaje / 100, los dos redondeados a dos
        decimales hacia arriba en el medio, y total = subtotal − monto.
        """
        errores = {}
        if self.cantidad is not None and self.producto_id is not None:
            por_peso = self.producto.tipo_medicion == Producto.TipoMedicion.PESO
            if not (self.producto.es_fraccionado and por_peso) and self.cantidad % 1:
                errores["cantidad"] = "La cantidad de este producto debe ser entera."

        if self.descuento_id is None and self.porcentaje_desc:
            errores["porcentaje_desc"] = "Un item sin descuento tiene porcentaje 0."
        if self.descuento_id is not None and self.porcentaje_desc == 0:
            errores["porcentaje_desc"] = "Un item con descuento no tiene porcentaje 0."

        if None not in (self.precio_unit, self.cantidad, self.sub_total):
            subtotal = (self.precio_unit * self.cantidad).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
            if self.sub_total != subtotal:
                errores["sub_total"] = "El subtotal debe ser el precio por la cantidad."
        if None not in (self.sub_total, self.porcentaje_desc, self.descuento_monto):
            monto = (self.sub_total * self.porcentaje_desc / 100).quantize(
                CENTAVOS, rounding=ROUND_HALF_UP
            )
            if self.descuento_monto != monto:
                errores["descuento_monto"] = "El monto debe ser el porcentaje del subtotal."
        if None not in (self.sub_total, self.descuento_monto, self.precio_total):
            if self.precio_total != self.sub_total - self.descuento_monto:
                errores["precio_total"] = "El total debe ser el subtotal menos el descuento."
        if errores:
            raise ValidationError(errores)


# ############################################################################
# HISTORIAL DE DESCUENTOS
# ############################################################################


class HistorialDescuento(models.Model):
    """
    Entrada del historial de descuentos: un item de una venta al que se le
    aplicó un descuento, con la copia de los datos del descuento y del producto.
    """

    class TipoDescuento(models.TextChoices):
        PLAZO = "Plazo", "Plazo"
        EXPIRACION = "Expiración", "Expiración"

    descuento = models.ForeignKey(
        "descuentos.Descuento",
        on_delete=models.PROTECT,
        related_name="historial",
        verbose_name="descuento",
    )
    venta = models.ForeignKey(
        Venta,
        on_delete=models.PROTECT,
        related_name="historial_descuentos",
        verbose_name="venta",
    )
    nombre_descuento = models.CharField("nombre del descuento", max_length=50)
    fecha_hora_registro = models.DateTimeField("fecha y hora de registro")
    tipo_descuento = models.CharField(
        "tipo de descuento", max_length=20, choices=TipoDescuento.choices
    )
    nombre_producto = models.CharField("nombre del producto", max_length=100)
    cod_producto = models.CharField("código del producto", max_length=20)
    porcentaje_desc = models.IntegerField(
        "porcentaje de descuento",
        validators=[
            MinValueValidator(1, "El porcentaje debe estar entre 1 y 99."),
            MaxValueValidator(99, "El porcentaje debe estar entre 1 y 99."),
        ],
    )
    cant_vendida = models.DecimalField(
        "cantidad vendida", max_digits=8, decimal_places=2, validators=[CANTIDAD_POSITIVA]
    )

    class Meta:
        verbose_name = "Entrada del historial de descuentos"
        verbose_name_plural = "Historial de descuentos"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_descuento__in=["Plazo", "Expiración"]),
                name="historialdescuento_tipo_valido",
            ),
            models.CheckConstraint(
                condition=Q(porcentaje_desc__gte=1, porcentaje_desc__lte=99),
                name="historialdescuento_porcentaje_entre_1_y_99",
            ),
            models.CheckConstraint(
                condition=Q(cant_vendida__gt=0),
                name="historialdescuento_cantidad_positiva",
            ),
        ]

    def __str__(self):
        return f"{self.nombre_descuento} — {self.cod_producto}"

    @classmethod
    def registrar_entrada_desc(cls, venta, items):
        """
        Registra una entrada por cada item de la venta que tiene descuento, con
        la copia de los datos del descuento y del producto, y con la fecha y hora
        de la venta. Los items sin descuento no se registran. Lo llama la venta
        al registrarse, dentro de su transacción.
        """
        for item in items:
            descuento = item.descuento
            if descuento is None:
                continue
            tipo = cls.TipoDescuento.PLAZO
            if isinstance(descuento, DescPorExpiracion):
                tipo = cls.TipoDescuento.EXPIRACION
            entrada = cls(
                descuento=descuento,
                venta=venta,
                nombre_descuento=descuento.nombre_desc,
                fecha_hora_registro=venta.fecha_hora,
                tipo_descuento=tipo,
                nombre_producto=item.nombre_producto,
                cod_producto=item.cod_producto,
                porcentaje_desc=item.porcentaje_desc,
                cant_vendida=item.cantidad,
            )
            entrada.full_clean()
            entrada.save()
