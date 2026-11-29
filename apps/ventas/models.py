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

import logging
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
from apps.inventario.models import CENTAVOS, CERO, Producto, formatear_decimal

from .servicios import cancelar_reservas_vencidas, unidades_en_cobro, unidades_reservadas

NO_NEGATIVO = MinValueValidator(CERO, "El importe no puede ser negativo.")
CANTIDAD_POSITIVA = MinValueValidator(CENTAVOS, "La cantidad debe ser mayor a 0.")
NO_PENDIENTE = "La orden de pago ya no está pendiente."

registro = logging.getLogger(__name__)


def importe(nombre):
    """Un importe de dos decimales, 0 o más."""
    return models.DecimalField(nombre, max_digits=10, decimal_places=2, validators=[NO_NEGATIVO])


def siguiente_codigo(modelo, prefijo, campo=None):
    """
    Devuelve el código que le corresponde al próximo registro de la tabla: el
    más alto que existe + 1, con el prefijo y ocho dígitos (VTA-00000001).

    El campo del código es `cod_` y el nombre del modelo (cod_venta), salvo que
    se indique otro: el del informe de ventas es cod_informe.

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

    campo = campo or f"cod_{modelo._meta.model_name}"
    ultimo = modelo.objects.order_by(f"-{campo}").values_list(campo, flat=True).first()
    numero = int(ultimo.split("-")[1]) + 1 if ultimo else 1
    return f"{prefijo}-{numero:08d}"


# ############################################################################
# RESERVA
# ############################################################################


class Reserva(models.Model):
    """
    Pedido de productos de un cliente, pendiente hasta que se confirma (y genera
    una venta) o se anula. Mientras está pendiente, aparta sus unidades sin
    sacarlas del stock: las demás operaciones no pueden usarlas. Dura
    DURACION desde que se hizo; pasado ese tiempo, se cancela sola.

    Guarda su subtotal, su descuento total y su total, como la venta: el total
    es el subtotal menos el descuento.
    """

    DURACION = timedelta(hours=48)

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
    subtotal = importe("subtotal")
    descuento_total = importe("descuento total")
    precio_total = importe("precio total")
    # Cuándo se hizo: las 48 horas de la reserva se cuentan desde acá.
    fecha_hora_reservado = models.DateTimeField("fecha y hora")
    # Cuándo se confirmó o se anuló; vacía mientras está pendiente.
    fecha_hora_finalizacion = models.DateTimeField(
        "fecha y hora de finalización", null=True, blank=True
    )
    estado = models.CharField("estado", max_length=20, choices=Estado.choices)

    class Meta:
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"
        constraints = [
            models.CheckConstraint(
                condition=Q(estado="Pendiente", fecha_hora_finalizacion__isnull=True)
                | ~Q(estado="Pendiente") & Q(fecha_hora_finalizacion__isnull=False),
                name="reserva_finalizacion_segun_estado",
            ),
            models.CheckConstraint(
                condition=Q(estado__in=["Pendiente", "Confirmada", "Anulada"]),
                name="reserva_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(subtotal__gte=0, descuento_total__gte=0, precio_total__gte=0),
                name="reserva_importes_no_negativos",
            ),
            models.CheckConstraint(
                condition=Q(precio_total=F("subtotal") - F("descuento_total")),
                name="reserva_total_igual_a_subtotal_menos_descuento",
            ),
            models.CheckConstraint(
                condition=Q(cod_reserva__regex=r"^RVA-[0-9]{8}$"),
                name="reserva_codigo_con_formato",
            ),
        ]

    def __str__(self):
        return self.cod_reserva

    def cancelar(self):
        """
        Cancela la reserva: queda "Anulada", con su cliente, sus items y sus
        importes tal como estaban. El stock y los lotes no cambian: sus unidades
        quedan libres.

        Solo se cancela una reserva "Pendiente". La reserva queda bloqueada
        hasta el final y se vuelve a leer de la base: si otro usuario la está
        cancelando o confirmando, espera y ve lo que dejó. Si se rechaza, la
        reserva queda con los datos de la base. Una reserva vencida se rechaza
        cancelada por vencida: el rechazo se lanza al terminar la transacción,
        para que esa cancelación quede hecha. Devuelve la reserva cancelada.
        """
        rechazo = None
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                try:
                    self.controlar_estado()
                except ValidationError as error:
                    rechazo = error
                else:
                    self.estado = self.Estado.ANULADA
                    self.fecha_hora_finalizacion = timezone.now()
                    self.save(update_fields=["estado", "fecha_hora_finalizacion"])
            if rechazo is not None:
                raise rechazo
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def controlar_estado(self):
        """
        Que la reserva siga pendiente, sin un cobro con Mercado Pago en curso y
        sin vencer; si no, lanza el error con el mensaje. Antes vence las
        órdenes pasadas de plazo: una orden vencida ya no traba la reserva.

        Una reserva vencida se cancela, como la tarea (con su anuncio y su
        correo al cliente), y queda anulada. El rechazo no debe deshacer esa
        cancelación: confirmar y cobrar la controlan antes de su transacción, y
        cancelar lanza el rechazo al terminar la suya.
        """
        if self.estado == self.Estado.ANULADA:
            raise ValidationError("La reserva ya está anulada.")
        if self.estado == self.Estado.CONFIRMADA:
            raise ValidationError("La reserva ya fue confirmada.")
        OrdenPago.vencer_pendientes()
        if self.orden_pendiente() is not None:
            raise ValidationError("La reserva tiene un cobro con Mercado Pago en curso.")
        if self.fecha_hora_reservado <= timezone.now() - self.DURACION:
            cancelar_reservas_vencidas()
            self.refresh_from_db()
            raise ValidationError(
                f"La reserva {self.cod_reserva} se canceló: pasaron 48 horas desde que se hizo."
            )

    def orden_pendiente(self):
        """La orden de Mercado Pago pendiente de la reserva, o None."""
        return self.ordenes_de_pago.filter(estado=OrdenPago.Estado.PENDIENTE).first()

    def controlar_stock(self):
        """
        Que haya stock para cada producto de la reserva y que cada item con
        descuento por expiración tenga su cantidad en su lote (aunque haya
        stock en otros lotes). Si no, lanza el error con un renglón por cada
        producto que no alcanza. Lee el stock y los lotes de la base.
        """
        from apps.inventario.models import Lote

        items = list(self.items.order_by("pk"))
        por_producto = {}
        for item in items:
            por_producto[item.producto_id] = (
                por_producto.get(item.producto_id, CERO) + item.cantidad
            )
        faltan = []
        for producto in Producto.objects.filter(pk__in=por_producto).order_by("pk"):
            if por_producto[producto.pk] > producto.cant_stock:
                faltan.append(f"{producto.cod_producto}: hay {producto.cant_stock_texto}.")
        for item in items:
            if item.fecha_expiracion_lote is None:
                continue
            lote = Lote.objects.filter(
                producto_id=item.producto_id, fecha_expiracion=item.fecha_expiracion_lote
            ).first()
            unidades = lote.cant_unidades if lote is not None else CERO
            if item.cantidad > unidades:
                faltan.append(
                    f"{item.cod_producto}: el lote del {item.fecha_expiracion_lote:%d/%m/%Y} "
                    f"tiene {formatear_decimal(unidades)}."
                )
        if faltan:
            raise ValidationError(
                " ".join(["No hay stock suficiente para confirmar la reserva.", *faltan])
            )

    def controlar_confirmacion(self, fecha=None):
        """
        Lo que impide confirmar la reserva en la fecha (por defecto, hoy): que ya
        no esté pendiente, que haya quedado obsoleta (entonces se cancela, con su
        anuncio y su correo, y queda cancelada) o que no haya stock. Si algo lo
        impide, lanza el error con el mensaje.
        """
        from .servicios import cancelar_reservas_obsoletas, descuento_obsoleto

        fecha = fecha or timezone.localdate()
        self.refresh_from_db()
        self.controlar_estado()
        descuento = descuento_obsoleto(self, fecha)
        if descuento is not None:
            cancelar_reservas_obsoletas(fecha)
            self.refresh_from_db()
            raise ValidationError(
                f"La reserva {self.cod_reserva} se canceló: el descuento "
                f'"{descuento.nombre_desc}" dejó de estar vigente.'
            )
        self.controlar_stock()

    def confirmar(self, usuario, metodo_de_pago, fecha_hora=None):
        """
        Confirma la reserva: registra la venta a partir de ella y la deja
        "Confirmada". Devuelve la venta.

        La venta copia los items de la reserva tal cual (no se recalcula), con
        el cliente, la relación con la reserva y, en cada item, su item de
        reserva; sin comentario. La ganancia se calcula con el precio de compra
        del día. Descuenta el stock: los items con descuento por expiración, de
        su lote; los demás, como cualquier venta, desde el lote que vence
        primero. Después revisa las otras reservas (un lote que se termina
        puede cancelarlas).

        Antes controla lo que lo impide (controlar_confirmacion: una reserva
        obsoleta queda cancelada). Después, en una transacción, bloquea primero
        los productos (en el orden de su id) y después la reserva, la vuelve a
        leer y vuelve a controlar su estado y el stock: dos confirmaciones
        simultáneas, o una confirmación y una cancelación, se hacen de a una. Si
        algo falla, no queda nada modificado.
        """
        from .servicios import cancelar_reservas_obsoletas

        fecha_hora = fecha_hora or timezone.now()
        fecha = timezone.localdate(fecha_hora)
        self.controlar_confirmacion(fecha)

        with transaction.atomic():
            ids = sorted(self.items.values_list("producto_id", flat=True).distinct())
            list(Producto.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
            reserva = type(self).objects.select_for_update().get(pk=self.pk)
            reserva.controlar_estado()
            reserva.controlar_stock()
            venta = reserva.registrar_venta(usuario, metodo_de_pago, fecha_hora, uuid.uuid4())
            reserva.apartar_stock()
            # Un lote que se terminó puede dejar obsoletas otras reservas.
            cancelar_reservas_obsoletas(fecha)
        self.refresh_from_db()
        return venta

    def registrar_venta(self, usuario, metodo_de_pago, fecha_hora, clave_cobro):
        """
        Registra la venta de la reserva y la deja "Confirmada". La venta copia
        los items tal cual (no se recalcula), con el cliente, la relación con la
        reserva y, en cada item, su item de reserva; sin comentario. La ganancia
        se calcula con el precio de compra del día. No toca el stock.

        Se llama dentro de una transacción, con la reserva bloqueada. Devuelve la
        venta.
        """
        items = [
            ItemVenta(
                item_reserva=item,
                producto=item.producto,
                descuento_id=item.descuento_id,
                cantidad=item.cantidad,
                precio_unit=item.precio_unit,
                porcentaje_desc=item.porcentaje_desc,
                sub_total=item.sub_total,
                descuento_monto=item.descuento_monto,
                precio_total=item.precio_total,
                nombre_producto=item.nombre_producto,
                cod_producto=item.cod_producto,
                tipo_producto=item.tipo_producto,
            )
            for item in self.items.order_by("pk")
        ]
        venta = Venta.guardar_venta(
            usuario,
            items,
            metodo_de_pago,
            None,
            fecha_hora,
            clave_cobro,
            cliente=self.cliente,
            reserva=self,
        )
        self.estado = self.Estado.CONFIRMADA
        self.fecha_hora_finalizacion = venta.fecha_hora
        self.save(update_fields=["estado", "fecha_hora_finalizacion"])
        return venta

    def apartar_stock(self):
        """
        Descuenta el stock de los items al confirmar la reserva (en efectivo o
        al aprobarse el cobro con Mercado Pago): el de cada producto y, de los
        lotes, los items con descuento por expiración de su lote y los demás,
        como cualquier venta, desde el que vence primero.

        Se llama dentro de una transacción, con los productos bloqueados.
        """
        items = list(self.items.order_by("pk"))
        # El stock de cada producto, sin tocar los lotes: se descuentan aparte.
        por_producto = {}
        for item in items:
            por_producto[item.producto_id] = (
                por_producto.get(item.producto_id, CERO) + item.cantidad
            )
        for producto_id, cantidad in por_producto.items():
            producto = Producto.objects.get(pk=producto_id).obtener_inst_hija
            producto.cant_stock -= cantidad
            producto.save(ajustar_lotes=False)

        for item in items:
            if item.fecha_expiracion_lote is not None:
                item.producto.descontar_del_lote(item.fecha_expiracion_lote, item.cantidad)
            else:
                item.producto.descontar_lotes(item.cantidad)

    def clean(self):
        """
        El total de la reserva es el subtotal menos el descuento, y la fecha de
        finalización existe si y solo si la reserva no está pendiente.
        """
        errores = {}
        importes = (self.subtotal, self.descuento_total, self.precio_total)
        if None not in importes and self.precio_total != self.subtotal - self.descuento_total:
            errores["precio_total"] = "El total debe ser el subtotal menos el descuento."
        pendiente = self.estado == self.Estado.PENDIENTE
        if pendiente and self.fecha_hora_finalizacion is not None:
            errores["fecha_hora_finalizacion"] = (
                "Una reserva pendiente no tiene fecha de finalización."
            )
        if not pendiente and self.fecha_hora_finalizacion is None:
            errores["fecha_hora_finalizacion"] = "Falta la fecha y hora de finalización."
        if errores:
            raise ValidationError(errores)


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
    # Cuándo se anuló; vacía mientras la venta está exitosa.
    fecha_hora_anulacion = models.DateTimeField("fecha y hora de anulación", null=True, blank=True)
    # Lo que se pierde al anular: 0 en una venta exitosa y en una devolución.
    perdida_anulacion = models.DecimalField(
        "pérdida por anulación",
        max_digits=10,
        decimal_places=2,
        default=CERO,
        validators=[NO_NEGATIVO],
    )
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
                    perdida_anulacion__gte=0,
                ),
                name="venta_importes_no_negativos",
            ),
            # La fecha de anulación existe solo en una venta anulada; una
            # exitosa no tiene pérdida por anulación.
            models.CheckConstraint(
                condition=Q(
                    estado="Exitosa", fecha_hora_anulacion__isnull=True, perdida_anulacion=0
                )
                | Q(estado="Anulada", fecha_hora_anulacion__isnull=False),
                name="venta_anulacion_segun_estado",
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
            # Ganancia o pérdida, nunca las dos. Una anulada por devolución no
            # tiene pérdida por anulación.
            models.CheckConstraint(
                condition=Q(ganancia=0) | Q(perdida=0),
                name="venta_ganancia_o_perdida",
            ),
            models.CheckConstraint(
                condition=~Q(razon_anulacion="Devolución") | Q(perdida_anulacion=0),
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

        Antes de controlar el stock cancela las reservas vencidas y elimina los
        lotes vencidos de los productos cargados, como las tareas programadas
        (pueden no haber corrido): esas unidades no se venden. Después controla
        cada producto: que esté activo, que tenga precio de venta, que cada
        cantidad sea mayor a 0 y válida para el producto (con hasta dos
        decimales solo en un fraccionado por peso) y que el total no supere lo
        disponible: el stock menos las unidades reservadas. Informa todos los
        errores juntos, cada uno en el código de su producto.

        Devuelve la venta con su subtotal, su descuento total y su total, y la
        lista de sus items, ninguno guardado: en el orden de carga y, dentro de
        un producto, primero el de mayor porcentaje.
        """
        # Las órdenes de Mercado Pago vencidas liberan antes sus unidades,
        # y las reservas vencidas se cancelan, con sus avisos.
        OrdenPago.vencer_pendientes()
        cancelar_reservas_vencidas()
        fecha = fecha or timezone.localdate()
        por_codigo = {}
        for codigo, cantidad in cargas:
            por_codigo.setdefault(codigo, []).append(Decimal(cantidad))
        if not por_codigo:
            raise ValidationError({"productos": "La venta debe tener al menos un producto."})

        for producto in Producto.objects.filter(
            cod_producto__in=por_codigo, baja=False, es_expirable=True
        ):
            producto.quitar_lotes_vencidos(fecha)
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
            else:
                reservadas = unidades_reservadas(producto)
                en_cobro = unidades_en_cobro(producto)
                disponible = producto.cant_stock - reservadas - en_cobro
                if sum(cantidades) > disponible and (reservadas or en_cobro):
                    # Un fraccionado por peso se lee en kilos; lo demás, en unidades.
                    en_kilos = producto.es_fraccionado and por_peso

                    def leer(cantidad):
                        return (
                            f"{formatear_decimal(cantidad)} kg" if en_kilos else str(int(cantidad))
                        )

                    apartado = []
                    if reservadas:
                        apartado.append(f"{leer(reservadas)} en reserva")
                    if en_cobro:
                        ordenes = (
                            ItemOrdenPago.objects.filter(
                                producto=producto, orden__estado=OrdenPago.Estado.PENDIENTE
                            )
                            .values("orden")
                            .distinct()
                            .count()
                        )
                        cobro = "en un cobro pendiente" if ordenes == 1 else "en cobros pendientes"
                        apartado.append(f"{leer(en_cobro)} {cobro}")
                    hay = f"hay {leer(disponible)} disponibles para vender"
                    errores[codigo] = "No hay stock suficiente: " + (
                        f"{hay} y {apartado[0]}."
                        if len(apartado) == 1
                        else f"{hay}, {apartado[0]} y {apartado[1]}."
                    )
                elif sum(cantidades) > disponible:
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
        # Los importes de la venta se guardan con hasta 99.999.999,99; el más alto
        # es el subtotal, antes de los descuentos.
        if subtotal >= Decimal("100000000"):
            raise ValidationError({"productos": "El total de la venta supera el máximo permitido."})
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

            venta = cls.guardar_venta(
                usuario,
                nuevos,
                metodo_de_pago,
                comentario,
                fecha_hora,
                clave_cobro or uuid.uuid4(),
            )

            for codigo, cantidad in cargas.items():
                producto = Producto.objects.get(cod_producto=codigo).obtener_inst_hija
                producto.cant_stock -= cantidad
                producto.save()
        return venta

    @classmethod
    def guardar_venta(
        cls,
        usuario,
        items,
        metodo_de_pago,
        comentario,
        fecha_hora,
        clave_cobro,
        cliente=None,
        reserva=None,
    ):
        """
        Guarda una venta ya controlada: la venta "Exitosa", con el código
        siguiente, sus items y el historial de descuentos, y calcula la ganancia
        o la pérdida con el precio de compra del momento.

        No bloquea, no compara y no descuenta el stock: eso lo hace quien la
        llama. La usan registrar() (después de comparar), la aprobación de una
        orden de Mercado Pago (con los items que se cobraron) y la confirmación
        de una reserva (con su cliente y la reserva).

        Devuelve la venta guardada.
        """
        subtotal = sum((item.sub_total for item in items), CERO)
        descuento_total = sum((item.descuento_monto for item in items), CERO)
        precio_total = subtotal - descuento_total

        # El costo se suma sin redondear y se redondea una sola vez, al final.
        costo = CERO
        for item in items:
            producto = item.producto.obtener_inst_hija
            paquete = producto.producto_origen if producto.es_fraccionado else producto
            por_unidad = paquete.precio_compra
            if producto.es_fraccionado:
                por_unidad = paquete.precio_compra / paquete.cant_paquete
            costo += por_unidad * item.cantidad
        diferencia = precio_total - costo.quantize(CENTAVOS, rounding=ROUND_HALF_UP)

        with transaction.atomic():
            venta = cls(
                cod_venta=siguiente_codigo(cls, "VTA"),
                clave_cobro=clave_cobro,
                usuario=usuario,
                fecha_hora=fecha_hora,
                metodo_de_pago=metodo_de_pago,
                comentario=comentario or None,
                estado=cls.Estado.EXITOSA,
                subtotal=subtotal,
                descuento_total=descuento_total,
                precio_total=precio_total,
                ganancia=max(diferencia, CERO),
                perdida=max(-diferencia, CERO),
                cliente=cliente,
                reserva=reserva,
            )
            venta.full_clean()
            venta.save()
            for item in items:
                item.venta = venta
                item.full_clean()
                item.save()
            HistorialDescuento.registrar_entrada_desc(venta, items)
        return venta

    def plazo_anulacion_vigente(self, fecha=None):
        """
        Indica si en ese día (por defecto, hoy) la venta todavía está dentro del
        plazo de anulación: hasta el día hábil 30 inclusive, contando desde el
        día siguiente a la venta en su fecha local (son hábiles de lunes a
        sábado). Solo mira el plazo, no el estado, y no cambia nada.
        """
        fecha = fecha or timezone.localdate()
        limite = timezone.localdate(self.fecha_hora)
        habiles = 0
        while habiles < 30:
            limite += timedelta(days=1)
            if limite.weekday() != 6:  # el domingo no es hábil
                habiles += 1
        return fecha <= limite

    def anular(self, razon_anulacion, notas_anulacion, fecha=None):
        """
        Anula la venta. Recibe la razón, las notas (opcionales; vacías se
        guardan nulas) y el día de la anulación (por defecto, hoy).

        Solo se anula una venta "Exitosa", hasta el día hábil 30 inclusive
        contando desde el día siguiente a la venta (son hábiles de lunes a
        sábado). Guarda la fecha y hora del momento. La ganancia y la pérdida
        de la venta no cambian; la pérdida por anulación es 0 con "Devolución"
        y, con otra razón, el costo de la mercadería (total − ganancia +
        pérdida). El stock, los items y el historial de descuentos no cambian.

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
                if not self.plazo_anulacion_vigente(fecha):
                    raise ValidationError("El plazo de anulación se encuentra vencido.")

                self.estado = self.Estado.ANULADA
                self.razon_anulacion = razon_anulacion
                self.notas_anulacion = notas_anulacion or None
                self.fecha_hora_anulacion = timezone.now()
                if razon_anulacion == self.RazonAnulacion.DEVOLUCION:
                    self.perdida_anulacion = CERO
                else:
                    self.perdida_anulacion = self.precio_total - self.ganancia + self.perdida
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

        anulada = self.estado == self.Estado.ANULADA
        if anulada and self.fecha_hora_anulacion is None:
            errores["fecha_hora_anulacion"] = "Falta la fecha y hora de anulación."
        if not anulada and self.fecha_hora_anulacion is not None:
            errores["fecha_hora_anulacion"] = "Solo una venta anulada tiene fecha de anulación."
        if self.perdida_anulacion and not anulada:
            errores["perdida_anulacion"] = "Solo una venta anulada tiene pérdida por anulación."
        if self.perdida_anulacion and self.razon_anulacion == self.RazonAnulacion.DEVOLUCION:
            errores["perdida_anulacion"] = (
                "Una venta anulada por devolución no tiene pérdida por anulación."
            )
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

    Con un descuento por expiración, el item guarda la fecha de vencimiento del
    lote del que salen sus unidades: la fecha identifica al lote, y se guarda
    la fecha y no una referencia al lote, que quedaría vacía al eliminarse.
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
    fecha_expiracion_lote = models.DateField("fecha de vencimiento del lote", null=True, blank=True)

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

        # Solo un item con descuento por expiración lleva la fecha de su lote, y
        # siempre la lleva.
        por_expiracion = (
            self.descuento_id is not None
            and DescPorExpiracion.objects.filter(pk=self.descuento_id).exists()
        )
        if por_expiracion and self.fecha_expiracion_lote is None:
            errores["fecha_expiracion_lote"] = (
                "Un item con descuento por expiración tiene la fecha del lote."
            )
        if not por_expiracion and self.fecha_expiracion_lote is not None:
            errores["fecha_expiracion_lote"] = (
                "Solo un item con descuento por expiración tiene la fecha del lote."
            )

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


# ############################################################################
# ORDEN DE PAGO DE MERCADO PAGO
# ############################################################################

# Los datos de cada item que guarda la orden: los mismos que compara registrar().
CAMPOS_ITEM = (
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


class OrdenPago(models.Model):
    """
    Lo que se cobra con Mercado Pago mientras se espera la confirmación de la
    pasarela (real o simulada). Aparta las unidades de forma pasiva, como una
    reserva: el stock no cambia, pero lo que está en la orden no se puede usar
    en otra venta, cobro, fraccionamiento o reserva. Si el pago se aprueba, se
    descuenta el stock y se registra la venta con lo que se cobró; si se
    rechaza, vence o se cancela, las unidades quedan libres.

    Los items de la orden de una venta común están en `ItemOrdenPago`, y de qué
    lote sale cada unidad con descuento por expiración, en `LoteOrdenPago`. La
    orden de una reserva no tiene items propios: son los de la reserva.

    Con el token de Mercado Pago configurado, la orden también se crea en
    Mercado Pago, que devuelve su identificador y el texto del QR que paga el
    cliente. "Sin registrar" es la orden que Mercado Pago dice pagada pero cuya
    venta no se pudo registrar: el sistema no devuelve el dinero, avisa.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        APROBADA = "Aprobada", "Aprobada"
        RECHAZADA = "Rechazada", "Rechazada"
        VENCIDA = "Vencida", "Vencida"
        CANCELADA = "Cancelada", "Cancelada"
        SIN_REGISTRAR = "Sin registrar", "Sin registrar"

    # La misma clave de cobro de la venta que genera: si la pasarela avisa dos
    # veces el mismo pago, se registra una sola venta.
    clave_cobro = models.UUIDField("clave de cobro", default=uuid.uuid4, unique=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ordenes_de_pago",
        verbose_name="cajero",
    )
    estado = models.CharField("estado", max_length=20, choices=Estado.choices)
    comentario = models.CharField(  # noqa: DJ001
        "comentario", max_length=200, null=True, blank=True
    )
    precio_total = importe("precio total")
    fecha_hora_creacion = models.DateTimeField("fecha y hora de creación")
    fecha_hora_vencimiento = models.DateTimeField("fecha y hora de vencimiento")
    venta = models.OneToOneField(
        Venta,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="orden_de_pago",
        verbose_name="venta",
    )
    # La reserva que se cobra, si la orden es de una reserva: al aprobarse se
    # registra la venta de la reserva y la reserva queda confirmada. Vacía en
    # las ventas comunes.
    reserva = models.ForeignKey(
        Reserva,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="ordenes_de_pago",
        verbose_name="reserva",
    )
    # La orden en Mercado Pago: su identificador (empieza con ORD) y el texto
    # del QR, para volver a dibujarlo si se vuelve a abrir la ventana del cobro.
    # Vacíos si la orden no se creó en Mercado Pago.
    id_mercadopago = models.CharField(  # noqa: DJ001
        "identificador en Mercado Pago", max_length=40, unique=True, null=True, blank=True
    )
    qr_mercadopago = models.TextField("QR de Mercado Pago", null=True, blank=True)  # noqa: DJ001

    class Meta:
        verbose_name = "Orden de pago"
        verbose_name_plural = "Órdenes de pago"
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    estado__in=[
                        "Pendiente",
                        "Aprobada",
                        "Rechazada",
                        "Vencida",
                        "Cancelada",
                        "Sin registrar",
                    ]
                ),
                name="orden_pago_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(precio_total__gte=0),
                name="orden_pago_total_no_negativo",
            ),
            # Solo una orden aprobada tiene venta, y la tiene siempre.
            models.CheckConstraint(
                condition=Q(estado="Aprobada", venta__isnull=False)
                | Q(venta__isnull=True) & ~Q(estado="Aprobada"),
                name="orden_pago_venta_segun_estado",
            ),
        ]

    def __str__(self):
        return f"Orden de pago {self.clave_cobro}"

    def clean(self):
        """La venta según el estado."""
        if self.estado == self.Estado.APROBADA and self.venta_id is None:
            raise ValidationError({"venta": "Una orden aprobada tiene su venta."})
        if self.estado != self.Estado.APROBADA and self.venta_id is not None:
            raise ValidationError({"venta": "Solo una orden aprobada tiene venta."})

    @classmethod
    def crear(cls, usuario, cargas, comentario):
        """
        Crea la orden de lo cargado, que vence a los minutos del plazo del cobro.

        Bloquea los productos (en el orden de su clave, como registrar) y arma
        la venta con todos sus controles (lo disponible ya descuenta lo
        reservado y lo que está en otros cobros). Guarda los items, en el orden
        de armar, y por cada item con descuento por expiración, de qué lotes
        salen sus unidades: de los lotes en anticipación del descuento, desde el
        que vence primero, solo lo que cada lote tiene sin reservar ni apartar
        por otro cobro. No descuenta el stock ni los lotes, no inicia la
        reposición y no registra la venta. Si algo falla, no queda nada
        guardado.

        Devuelve la orden.
        """
        from .servicios import unidades_en_cobro_por_lote, unidades_reservadas_por_lote

        with transaction.atomic():
            list(
                Producto.objects.select_for_update()
                .filter(cod_producto__in=[codigo for codigo, _ in cargas])
                .order_by("pk")
            )
            # Armar vence antes las órdenes pasadas de plazo.
            venta, items = Venta.armar(cargas)
            ahora = timezone.now()
            orden = cls(
                usuario=usuario,
                estado=cls.Estado.PENDIENTE,
                comentario=comentario or None,
                precio_total=venta.precio_total,
                fecha_hora_creacion=ahora,
                fecha_hora_vencimiento=ahora
                + timedelta(minutes=settings.MERCADOPAGO_PLAZO_MINUTOS),
            )
            orden.full_clean()
            orden.save()

            fecha = timezone.localdate(ahora)
            for item in items:
                guardado = ItemOrdenPago(
                    orden=orden,
                    **{campo: getattr(item, campo) for campo in CAMPOS_ITEM},
                )
                guardado.full_clean()
                guardado.save()
                expiracion = DescPorExpiracion.objects.filter(pk=item.descuento_id).first()
                if expiracion is None:
                    continue
                # Lo libre de cada lote: sin lo reservado ni lo apartado por los
                # cobros, incluidos los items de esta orden ya guardados.
                ocupadas = unidades_reservadas_por_lote(item.producto)
                for vence, unidades in unidades_en_cobro_por_lote(item.producto).items():
                    ocupadas[vence] = ocupadas.get(vence, CERO) + unidades
                resto = item.cantidad
                for vence, unidades in sorted(expiracion.lotes_en_anticipacion(fecha).items()):
                    if resto <= 0:
                        break
                    libres = unidades - ocupadas.get(vence, CERO)
                    if libres <= 0:
                        continue
                    parte = min(libres, resto)
                    lote = LoteOrdenPago(item=guardado, fecha_expiracion_lote=vence, cantidad=parte)
                    lote.full_clean()
                    lote.save()
                    resto -= parte
        orden.crear_en_mercadopago()
        return orden

    @classmethod
    def crear_de_reserva(cls, usuario, reserva):
        """
        Crea la orden de pago de la reserva, que vence a los minutos del plazo
        del cobro, con el total de la reserva y sin items propios: los items son
        los de la reserva, que sigue apartando sus unidades.

        Antes controla lo que impide confirmar la reserva (una reserva obsoleta
        queda cancelada). Después, en una transacción, bloquea los productos (en
        el orden de su id) y después la reserva, y vuelve a controlar su estado
        (también que no tenga otra orden pendiente) y el stock. No aparta nada:
        la reserva sigue pendiente. Si algo falla, no queda nada guardado.

        Devuelve la orden.
        """
        reserva.controlar_confirmacion()
        with transaction.atomic():
            ids = sorted(reserva.items.values_list("producto_id", flat=True).distinct())
            list(Producto.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
            reserva = Reserva.objects.select_for_update().get(pk=reserva.pk)
            reserva.controlar_estado()
            reserva.controlar_stock()
            ahora = timezone.now()
            orden = cls(
                usuario=usuario,
                estado=cls.Estado.PENDIENTE,
                comentario=None,
                precio_total=reserva.precio_total,
                fecha_hora_creacion=ahora,
                fecha_hora_vencimiento=ahora
                + timedelta(minutes=settings.MERCADOPAGO_PLAZO_MINUTOS),
                reserva=reserva,
            )
            orden.full_clean()
            orden.save()
        orden.crear_en_mercadopago()
        return orden

    def crear_en_mercadopago(self):
        """
        Con el token de Mercado Pago, crea la orden también allá y guarda su
        identificador y el texto del QR. Si Mercado Pago no la crea, la orden se
        cancela (sus unidades quedan libres) y se rechaza con el aviso para el
        cajero. Se llama con la orden ya guardada, fuera de la transacción: el
        pedido a Mercado Pago no retiene los bloqueos de los productos.
        """
        from .mercadopago import FallaMercadoPago, crear_orden

        if not settings.MERCADOPAGO_ACCESS_TOKEN:
            return
        try:
            self.id_mercadopago, self.qr_mercadopago = crear_orden(self)
        except FallaMercadoPago:
            registro.warning(
                "Mercado Pago no creó la orden de pago %s.", self.clave_cobro, exc_info=True
            )
            self.terminar(self.Estado.CANCELADA)
            raise ValidationError(
                "No se pudo generar el cobro con Mercado Pago. "
                "Intente nuevamente o elija otro método de pago.",
                code="orden_sin_mercadopago",
            ) from None
        type(self).objects.filter(pk=self.pk).update(
            id_mercadopago=self.id_mercadopago, qr_mercadopago=self.qr_mercadopago
        )

    def items_de_la_orden(self):
        """Los items que se cobraron, sin guardar, para registrar o mostrar la venta."""
        return [
            ItemVenta(**{campo: getattr(item, campo) for campo in CAMPOS_ITEM})
            for item in self.items.order_by("pk")
        ]

    def cargas_de_la_orden(self):
        """
        Lo cargado, rearmado desde los items: un par (código, cantidad) por
        producto, sumando sus items, en el orden en que se cargaron. La orden de
        una reserva no tiene nada cargado.
        """
        cargas = {}
        for item in self.items.order_by("pk"):
            cargas[item.cod_producto] = cargas.get(item.cod_producto, CERO) + item.cantidad
        return list(cargas.items())

    def controlar_stock(self):
        """
        Que haya stock para cada producto de la orden y que cada lote del que
        salen unidades con descuento por expiración las tenga. Si no, lanza el
        error ("orden_sin_stock") con un renglón por cada producto que no
        alcanza. Lee el stock y los lotes de la base.
        """
        from apps.inventario.models import Lote

        items = list(self.items.order_by("pk"))
        por_producto = {}
        for item in items:
            por_producto[item.producto_id] = (
                por_producto.get(item.producto_id, CERO) + item.cantidad
            )
        faltan = []
        for producto in Producto.objects.filter(pk__in=por_producto).order_by("pk"):
            if por_producto[producto.pk] > producto.cant_stock:
                faltan.append(f"{producto.cod_producto}: hay {producto.cant_stock_texto}.")
        for item in items:
            for parte in item.lotes.order_by("fecha_expiracion_lote"):
                lote = Lote.objects.filter(
                    producto_id=item.producto_id, fecha_expiracion=parte.fecha_expiracion_lote
                ).first()
                unidades = lote.cant_unidades if lote is not None else CERO
                if parte.cantidad > unidades:
                    faltan.append(
                        f"{item.cod_producto}: el lote del "
                        f"{parte.fecha_expiracion_lote:%d/%m/%Y} "
                        f"tiene {formatear_decimal(unidades)}."
                    )
        if faltan:
            raise ValidationError(
                [
                    ValidationError(mensaje, code="orden_sin_stock")
                    for mensaje in ["No hay stock suficiente para registrar la venta.", *faltan]
                ]
            )

    def descontar_stock(self):
        """
        Descuenta el stock de los items de la venta común: el de cada producto
        (si queda bajo el umbral, inventario inicia la reposición) y, de los
        lotes, primero las unidades que no salen de un lote apartado, como
        cualquier venta, desde el lote libre que vence primero, y después las
        de cada lote apartado, de ese lote.

        Se llama dentro de una transacción, con los productos bloqueados.
        """
        items = list(self.items.order_by("pk"))
        por_producto = {}
        for item in items:
            por_producto[item.producto_id] = (
                por_producto.get(item.producto_id, CERO) + item.cantidad
            )
        for producto_id, cantidad in por_producto.items():
            producto = Producto.objects.get(pk=producto_id).obtener_inst_hija
            producto.cant_stock -= cantidad
            producto.save(ajustar_lotes=False)

        # Las unidades sin lote apartado primero: así saltean los lotes de esta
        # orden, que todavía cuentan como apartados.
        partes = {item.pk: list(item.lotes.all()) for item in items}
        for item in items:
            sin_lote = item.cantidad - sum((p.cantidad for p in partes[item.pk]), CERO)
            if sin_lote > 0:
                Producto.objects.get(pk=item.producto_id).obtener_inst_hija.descontar_lotes(
                    sin_lote
                )
        for item in items:
            for parte in partes[item.pk]:
                Producto.objects.get(pk=item.producto_id).obtener_inst_hija.descontar_del_lote(
                    parte.fecha_expiracion_lote, parte.cantidad
                )

    def aprobar(self, confirmado_por_mercadopago=False):
        """
        El pago se aprobó: descuenta el stock y registra la venta con los items
        de la orden, tal como se cobraron, aunque después hayan cambiado los
        precios o los descuentos. La de una reserva, como al confirmarla con
        efectivo: la venta de la reserva, que queda confirmada.

        La orden queda bloqueada y se vuelve a leer: si dos avisos llegan a la
        vez, el segundo espera y se rechaza. Una orden que ya no está pendiente
        se rechaza (orden_no_pendiente) sin cambiar nada; una cuyo plazo terminó
        se vence y se rechaza (orden_vencida), salvo que el pago lo haya
        confirmado Mercado Pago: el cliente pagó mientras la orden seguía
        pendiente. Antes de descontar se controla el
        stock; si falta, se rechaza (orden_sin_stock) sin cambiar nada y la
        orden sigue pendiente. Si el registro falla, la orden sigue pendiente.

        Devuelve la venta registrada.
        """
        from .servicios import cancelar_reservas_obsoletas

        with transaction.atomic():
            orden = type(self).objects.select_for_update().get(pk=self.pk)
            if orden.estado != self.Estado.PENDIENTE:
                raise ValidationError(NO_PENDIENTE, code="orden_no_pendiente")
            vencida = (
                not confirmado_por_mercadopago and timezone.now() >= orden.fecha_hora_vencimiento
            )
            if vencida:
                orden.terminar(self.Estado.VENCIDA)
            elif orden.reserva_id is None:
                ids = sorted(orden.items.values_list("producto_id", flat=True).distinct())
                list(Producto.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
                orden.controlar_stock()
                orden.descontar_stock()
                venta = Venta.guardar_venta(
                    orden.usuario,
                    orden.items_de_la_orden(),
                    Venta.MetodoPago.MERCADO_PAGO,
                    orden.comentario,
                    timezone.now(),
                    orden.clave_cobro,
                )
            else:
                # La orden de una reserva: como al confirmarla con efectivo. Los
                # productos se bloquean antes que la reserva.
                reserva = Reserva.objects.get(pk=orden.reserva_id)
                ids = sorted(reserva.items.values_list("producto_id", flat=True).distinct())
                list(Producto.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
                reserva = Reserva.objects.select_for_update().get(pk=orden.reserva_id)
                try:
                    reserva.controlar_stock()
                except ValidationError as error:
                    raise ValidationError(
                        [ValidationError(m, code="orden_sin_stock") for m in error.messages]
                    ) from error
                venta = reserva.registrar_venta(
                    orden.usuario,
                    Venta.MetodoPago.MERCADO_PAGO,
                    timezone.now(),
                    orden.clave_cobro,
                )
                reserva.apartar_stock()
            if not vencida:
                orden.estado = self.Estado.APROBADA
                orden.venta = venta
                orden.full_clean()
                orden.save()
                # Un lote que se terminó puede dejar obsoletas otras reservas.
                cancelar_reservas_obsoletas()
        self.refresh_from_db()
        # Fuera de la transacción: el vencimiento queda guardado.
        if vencida:
            raise ValidationError("El pago no se confirmó dentro del plazo.", code="orden_vencida")
        return venta

    def terminar(self, estado):
        """
        El pago se rechazó, la orden venció o el cajero la canceló: deja la
        orden en ese estado y sus unidades quedan libres. No cambia el stock ni
        los lotes, porque no se descontó nada. Una orden que ya no está
        pendiente se rechaza (orden_no_pendiente) sin cambiar nada.
        """
        if estado not in (self.Estado.RECHAZADA, self.Estado.VENCIDA, self.Estado.CANCELADA):
            raise ValidationError("Una orden solo se rechaza, se vence o se cancela.")
        with transaction.atomic():
            orden = type(self).objects.select_for_update().get(pk=self.pk)
            if orden.estado != self.Estado.PENDIENTE:
                raise ValidationError(NO_PENDIENTE, code="orden_no_pendiente")
            orden.estado = estado
            orden.save()
        self.refresh_from_db()

    @classmethod
    def vencer_pendientes(cls):
        """
        Vence las órdenes pendientes cuyo plazo terminó: sus unidades quedan
        libres.

        A una orden creada en Mercado Pago antes se le pregunta su estado, sin
        bloquear nada: si ya está pagada, se aprueba en lugar de vencerla; si
        no, se cancela allá y se vence.

        Nunca espera: si una orden está bloqueada por otra operación en curso,
        la saltea y la vence la llamada siguiente. Así la pueden llamar, antes
        de usar el stock, las operaciones que lo usan, sin trabarse con las que
        estén en curso. Si una orden falla, lo registra en el log y sigue con
        las demás.
        """
        from .mercadopago import antes_de_vencer

        vencidas = cls.objects.filter(
            estado=cls.Estado.PENDIENTE, fecha_hora_vencimiento__lte=timezone.now()
        ).order_by("pk")
        for pk in vencidas.values_list("pk", flat=True):
            try:
                if antes_de_vencer(cls.objects.get(pk=pk)):
                    continue
                with transaction.atomic():
                    orden = (
                        cls.objects.select_for_update(skip_locked=True)
                        .filter(pk=pk, estado=cls.Estado.PENDIENTE)
                        .first()
                    )
                    if orden is None:
                        continue
                    orden.terminar(cls.Estado.VENCIDA)
            except Exception:
                registro.exception("No se pudo vencer la orden de pago %s.", pk)


class ItemOrdenPago(models.Model):
    """
    Item de la orden de pago de una venta común, tal como se armó y se cobró:
    la copia de los datos del producto, el descuento aplicado y los importes,
    con las mismas reglas que el item de la venta.
    """

    orden = models.ForeignKey(
        OrdenPago, on_delete=models.CASCADE, related_name="items", verbose_name="orden de pago"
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
        verbose_name = "Item de la orden de pago"
        verbose_name_plural = "Items de la orden de pago"
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_producto__in=Producto.TipoProducto.values),
                name="itemordenpago_tipo_producto_valido",
            ),
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="itemordenpago_cantidad_positiva",
            ),
            # Sin descuento, porcentaje 0; con descuento, de 1 a 99.
            models.CheckConstraint(
                condition=Q(descuento__isnull=True, porcentaje_desc=0)
                | Q(descuento__isnull=False, porcentaje_desc__gte=1, porcentaje_desc__lte=99),
                name="itemordenpago_porcentaje_segun_descuento",
            ),
            models.CheckConstraint(
                condition=Q(
                    precio_unit__gte=0,
                    sub_total__gte=0,
                    descuento_monto__gte=0,
                    precio_total__gte=0,
                ),
                name="itemordenpago_importes_no_negativos",
            ),
            # Los importes cuadran, como en el item de la venta.
            models.CheckConstraint(
                condition=Q(sub_total=Round(F("precio_unit") * F("cantidad"), 2)),
                name="itemordenpago_subtotal_igual_a_precio_por_cantidad",
            ),
            models.CheckConstraint(
                condition=Q(descuento_monto=Round(F("sub_total") * F("porcentaje_desc") / 100, 2)),
                name="itemordenpago_monto_igual_a_porcentaje_del_subtotal",
            ),
            models.CheckConstraint(
                condition=Q(precio_total=F("sub_total") - F("descuento_monto")),
                name="itemordenpago_total_igual_a_subtotal_menos_monto",
            ),
        ]

    def __str__(self):
        return f"{self.cod_producto} × {self.cantidad}"

    def clean(self):
        """Las reglas del item de la venta: la cantidad, el porcentaje y los importes."""
        ItemVenta.clean(self)


class LoteOrdenPago(models.Model):
    """
    De qué lote salen las unidades de un item de la orden con descuento por
    expiración: la fecha de vencimiento identifica al lote, como en el item de
    la reserva.
    """

    item = models.ForeignKey(
        ItemOrdenPago, on_delete=models.CASCADE, related_name="lotes", verbose_name="item"
    )
    fecha_expiracion_lote = models.DateField("fecha de vencimiento del lote")
    cantidad = models.DecimalField(
        "cantidad", max_digits=8, decimal_places=2, validators=[CANTIDAD_POSITIVA]
    )

    class Meta:
        verbose_name = "Lote de un item de la orden de pago"
        verbose_name_plural = "Lotes de los items de la orden de pago"
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="loteordenpago_cantidad_positiva",
            ),
            models.UniqueConstraint(
                fields=["item", "fecha_expiracion_lote"],
                name="loteordenpago_un_lote_por_item",
            ),
        ]

    def __str__(self):
        return f"{self.fecha_expiracion_lote:%d/%m/%Y} × {self.cantidad}"
