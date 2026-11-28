"""
Modelos del módulo de Clientes — Gestión Gama.

El cliente registrado de la ferretería, con las reglas de sus datos y sus
operaciones: el alta, la modificación, las reservas pendientes y la baja, que
es lógica (conserva sus datos, sus reservas y sus ventas). Y el enlace de
reserva que recibe con el aviso de una promoción, con el que reserva productos
del descuento.
"""

import hashlib
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator, RegexValidator
from django.db import IntegrityError, models, transaction
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import CENTAVOS, Producto, formatear_decimal
from apps.ventas.servicios import (
    cancelar_reservas_vencidas,
    unidades_en_cobro,
    unidades_en_cobro_por_lote,
    unidades_reservadas,
    unidades_reservadas_por_lote,
    vencer_cobros_pendientes,
)


class Cliente(models.Model):
    """
    Cliente registrado de la ferretería. El DNI lo identifica: no puede haber
    dos clientes con el mismo DNI, aunque uno esté dado de baja. El teléfono y
    el correo pueden repetirse.
    """

    nombre_cliente = models.CharField(
        "nombre",
        max_length=50,
        validators=[RegexValidator(r"\A[A-Za-zÁÉÍÓÚáéíóúÜüÑñ ]+\Z")],
        error_messages={
            "blank": "El nombre es obligatorio.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
            "invalid": "El nombre solo puede tener letras y espacios.",
        },
    )
    apellido_cliente = models.CharField(
        "apellido",
        max_length=50,
        validators=[RegexValidator(r"\A[A-Za-zÁÉÍÓÚáéíóúÜüÑñ ]+\Z")],
        error_messages={
            "blank": "El apellido es obligatorio.",
            "max_length": "El apellido no puede superar los 50 caracteres.",
            "invalid": "El apellido solo puede tener letras y espacios.",
        },
    )
    # Solo los dígitos del 0 al 9, sin empezar con 0: así cada persona tiene
    # una sola forma de escribir su DNI.
    dni_cliente = models.CharField(
        "DNI",
        max_length=15,
        unique=True,
        validators=[RegexValidator(r"\A[1-9][0-9]{6,7}\Z")],
        error_messages={
            "blank": "El DNI es obligatorio.",
            "invalid": "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.",
        },
    )
    # El dominio tiene que tener su extensión: no se admite "localhost" ni una
    # dirección IP entre corchetes.
    correo_cliente = models.CharField(
        "correo electrónico",
        max_length=100,
        validators=[EmailValidator(allowlist=[]), RegexValidator(r"@\[", inverse_match=True)],
        error_messages={
            "blank": "El correo es obligatorio.",
            "max_length": "El correo no puede superar los 100 caracteres.",
            "invalid": "El correo debe tener el formato nombre@dominio.extensión.",
        },
    )
    telefono_cliente = models.CharField(
        "teléfono",
        max_length=20,
        validators=[RegexValidator(r"\A[0-9]{10,15}\Z")],
        error_messages={
            "blank": "El teléfono es obligatorio.",
            "invalid": "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
        },
    )
    baja = models.BooleanField("dado de baja", default=False)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return f"{self.apellido_cliente}, {self.nombre_cliente}"

    def clean_fields(self, exclude=None):
        """
        Controla las reglas de cada dato. En el DNI y el teléfono, el formato
        ya limita el largo: si el formato falla, no se informa además el tope
        de la columna, que tiene el mensaje genérico de Django.
        """
        try:
            super().clean_fields(exclude=exclude)
        except ValidationError as error:
            errores = error.error_dict
            for campo in ("dni_cliente", "telefono_cliente"):
                lista = errores.get(campo, [])
                if any(e.code != "max_length" for e in lista):
                    errores[campo] = [e for e in lista if e.code != "max_length"]
            raise ValidationError(errores)

    def clean(self):
        """El DNI no puede tenerlo otro cliente, tampoco uno dado de baja: el error lo nombra."""
        existente = (
            type(self).objects.filter(dni_cliente=self.dni_cliente).exclude(pk=self.pk).first()
        )
        if existente:
            dado_de_baja = " (dado de baja)" if existente.baja else ""
            raise ValidationError(
                {"dni_cliente": (f'Ya existe un cliente con ese DNI: "{existente}"{dado_de_baja}.')}
            )

    @classmethod
    def crear(cls, nombre, apellido, dni, correo, telefono):
        """
        Registra un cliente activo con esos datos, sin los espacios de los
        extremos, y lo devuelve. Si algún dato es inválido, informa todos los
        errores juntos, cada uno en su dato, y no registra nada.

        Si otro alta con el mismo DNI se registró mientras tanto, la base lo
        rechaza: se vuelve a validar, para informar el error del DNI repetido.
        """
        cliente = cls(
            nombre_cliente=nombre.strip(),
            apellido_cliente=apellido.strip(),
            dni_cliente=dni.strip(),
            correo_cliente=correo.strip(),
            telefono_cliente=telefono.strip(),
        )
        cliente.full_clean(validate_unique=False)
        try:
            with transaction.atomic():
                cliente.save()
        except IntegrityError:
            cliente.full_clean(validate_unique=False)
            raise
        return cliente

    def modificar(self, nombre, apellido, correo, telefono):
        """
        Modifica el nombre, el apellido, el correo y el teléfono, sin los
        espacios de los extremos, y devuelve el cliente. El DNI no se modifica.

        Se hace con el cliente bloqueado y releído, para que una baja
        simultánea no se pierda: un cliente dado de baja no se modifica. Si
        algún dato es inválido, no cambia nada.
        """
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                self.controlar_estado()
                self.nombre_cliente = nombre.strip()
                self.apellido_cliente = apellido.strip()
                self.correo_cliente = correo.strip()
                self.telefono_cliente = telefono.strip()
                self.full_clean(validate_unique=False)
                self.save(
                    update_fields=[
                        "nombre_cliente",
                        "apellido_cliente",
                        "correo_cliente",
                        "telefono_cliente",
                    ]
                )
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def reservas_pendientes(self):
        """Las reservas pendientes del cliente, ordenadas por código."""
        pendiente = self.reservas.model.Estado.PENDIENTE
        return self.reservas.filter(estado=pendiente).order_by("cod_reserva")

    def controlar_estado(self, para_la_baja=False):
        """
        Controla que se pueda operar sobre el cliente: que no esté dado de
        baja y, para darlo de baja, que no tenga reservas pendientes, que se
        informan. Si no se puede, lanza el error con el mensaje para el
        usuario.
        """
        if self.baja:
            raise ValidationError("El cliente ya está dado de baja.")
        if para_la_baja:
            pendientes = [reserva.cod_reserva for reserva in self.reservas_pendientes()]
            if pendientes:
                raise ValidationError(
                    f"El cliente tiene reservas pendientes: {', '.join(pendientes)}."
                )

    def dar_baja(self):
        """
        Da de baja al cliente, de forma lógica: conserva sus datos, sus
        reservas y sus ventas. No se da de baja si ya lo está o si tiene
        reservas pendientes, que se informan.

        Se hace con el cliente bloqueado y releído, para que dos operaciones
        simultáneas sobre el mismo cliente se hagan de a una.
        """
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                self.controlar_estado(para_la_baja=True)
                self.baja = True
                self.save(update_fields=["baja"])
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def reactivar(self):
        """
        Vuelve a dejar activo a un cliente dado de baja, con sus datos, sus
        reservas y sus ventas. Solo se reactiva un cliente dado de baja.

        Se hace con el cliente bloqueado y releído, para que dos operaciones
        simultáneas sobre el mismo cliente se hagan de a una.
        """
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if not self.baja:
                    raise ValidationError("El cliente no está dado de baja.")
                self.baja = False
                self.save(update_fields=["baja"])
        except ValidationError:
            self.refresh_from_db()
            raise
        return self


class EnlaceReserva(models.Model):
    """
    El enlace de reserva que recibe un cliente con el aviso de una promoción, y
    el registro de ese envío: a quién, de qué descuento, cuándo, si el correo
    salió y cuándo se usó el enlace (vacío mientras no se use).

    La base no guarda el código del enlace sino su huella (SHA-256): una copia
    de la base no permite usar los enlaces vigentes. El enlace vence a las 24
    horas del envío y se usa una sola vez.
    """

    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="enlaces_reserva", verbose_name="cliente"
    )
    descuento = models.ForeignKey(
        "descuentos.Descuento",
        on_delete=models.PROTECT,
        related_name="enlaces_reserva",
        verbose_name="descuento",
    )
    codigo_enlace = models.CharField("huella del código", max_length=64, unique=True)
    fecha_hora_envio = models.DateTimeField("fecha y hora del envío")
    enviado = models.BooleanField("enviado", default=False)
    fecha_hora_uso = models.DateTimeField("fecha y hora de uso", null=True, blank=True)

    class Meta:
        verbose_name = "Enlace de reserva"
        verbose_name_plural = "Enlaces de reserva"

    def __str__(self):
        return f"{self.cliente} - {self.descuento}"

    @property
    def vencimiento(self):
        """El momento en que el enlace deja de valer: 24 horas después del envío."""
        return self.fecha_hora_envio + timedelta(hours=24)

    @classmethod
    def abrir(cls, codigo, ahora=None, bloquear=False):
        """
        Busca el enlace por su código y controla que se pueda usar. Devuelve el
        enlace, su descuento (por plazo o por expiración) y la oferta: los
        productos que se pueden reservar (ver oferta_del_descuento).

        Si no se puede usar, lanza el error con el mensaje para el cliente, en
        este orden: un código que no existe, el de un correo que no salió o el
        de un cliente dado de baja no son válidos (el mismo mensaje, para no
        dar información a quien pruebe códigos); después, si ya se usó; si un
        aviso nuevo de la misma promoción lo reemplazó (solo vale el último
        enlace de cada promoción, aunque el correo nuevo no haya salido); si
        pasaron más de 24 horas desde el envío; y si el descuento ya no se
        aplica o no le queda ningún producto para reservar.

        Con bloquear, dentro de una transacción, bloquea el enlace, el cliente y
        los productos, y los lee después de bloquearlos: dos reservas con el
        mismo enlace, o una reserva y la baja del cliente, se hacen de a una.
        """
        ahora = ahora or timezone.now()
        enlaces = cls.objects.select_for_update() if bloquear else cls.objects
        enlace = enlaces.filter(codigo_enlace=hashlib.sha256(codigo.encode()).hexdigest()).first()
        if enlace is None or not enlace.enviado:
            raise ValidationError("El enlace no es válido.", code="enlace")
        clientes = Cliente.objects.select_for_update() if bloquear else Cliente.objects
        enlace.cliente = clientes.get(pk=enlace.cliente_id)
        if enlace.cliente.baja:
            raise ValidationError("El enlace no es válido.", code="enlace")
        if enlace.fecha_hora_uso is not None:
            raise ValidationError(
                "El enlace ya fue utilizado para realizar una reserva.", code="enlace"
            )
        posteriores = cls.objects.filter(
            cliente_id=enlace.cliente_id, descuento_id=enlace.descuento_id, pk__gt=enlace.pk
        )
        if posteriores.exists():
            raise ValidationError(
                "El enlace ya no es válido: te enviamos uno más nuevo para esta promoción.",
                code="enlace",
            )
        if ahora > enlace.vencimiento:
            raise ValidationError(
                "El enlace expiró: pasaron más de 24 horas desde su envío.", code="enlace"
            )

        descuento = (
            DescPorPlazo.objects.filter(pk=enlace.descuento_id).first()
            or DescPorExpiracion.objects.filter(pk=enlace.descuento_id).first()
        )
        oferta = oferta_del_descuento(descuento, timezone.localdate(ahora), bloquear)
        if not oferta:
            raise ValidationError("La promoción ya no está disponible.", code="enlace")
        return enlace, descuento, oferta

    @classmethod
    def reservar(cls, codigo, cantidades, mostrados, fecha_hora=None):
        """
        Registra la reserva del cliente con el enlace, pendiente, y deja el
        enlace usado.

        Recibe el código del enlace, las cantidades validadas por producto
        ({código: cantidad}) y el precio y el porcentaje que la página mostró de
        cada uno ({código: (precio, porcentaje)}); la fecha y hora, por
        defecto, ahora. Devuelve la reserva.

        Cada item lleva el descuento de la promoción del enlace, aunque ese día
        el producto tenga otro mayor. En un descuento por expiración, la
        cantidad se separa en un item por lote, desde el que vence primero. Los
        importes se calculan como en la venta. El stock no cambia: la reserva
        aparta sus unidades sin sacarlas del stock.

        Antes vence los cobros con Mercado Pago pasados de plazo y cancela las
        reservas vencidas, para que lo disponible no las cuente.

        Todo se hace en una transacción, con el enlace, el cliente y los
        productos bloqueados, y los precios, los porcentajes y lo disponible se
        toman de esa misma lectura. Si el enlace ya no se puede usar, si lo
        mostrado ya no es lo actual (o un producto ya no se ofrece) o si no
        alcanzan las unidades, no registra nada y el enlace no se gasta.
        """
        from apps.auditoria.servicios import instancia
        from apps.ventas.models import ItemReserva, Reserva, siguiente_codigo

        from .auditoria import registrar_nueva_reserva

        fecha_hora = fecha_hora or timezone.now()
        vencer_cobros_pendientes()
        cancelar_reservas_vencidas(fecha_hora)
        with transaction.atomic():
            enlace, descuento, oferta = cls.abrir(codigo, fecha_hora, bloquear=True)
            enlace_antes = instancia(enlace)
            por_codigo = {fila["producto"].cod_producto: fila for fila in oferta}
            if not cantidades:
                raise ValidationError("Seleccioná al menos un producto.")
            for cod_producto in cantidades:
                fila = por_codigo.get(cod_producto)
                if fila is None or mostrados.get(cod_producto) != (
                    fila["producto"].precio_venta,
                    fila["porcentaje"],
                ):
                    raise ValidationError(
                        "Los datos de la promoción cambiaron. Revisá tu reserva y volvé a "
                        "enviarla.",
                        code="cambiaron",
                    )
            faltan = {
                f"cantidad_{cod_producto}": (
                    "No hay unidades suficientes: hay "
                    f"{disponible_texto(por_codigo[cod_producto])}."
                )
                for cod_producto, cantidad in cantidades.items()
                if cantidad > por_codigo[cod_producto]["disponible"]
            }
            if faltan:
                raise ValidationError(faltan)

            items = []
            for fila in oferta:
                producto = fila["producto"]
                if producto.cod_producto not in cantidades:
                    continue
                for cantidad, vencimiento in repartir_en_lotes(
                    fila, cantidades[producto.cod_producto]
                ):
                    sub_total, monto, total = importes(
                        producto.precio_venta, cantidad, fila["porcentaje"]
                    )
                    items.append(
                        ItemReserva(
                            producto=producto,
                            descuento=descuento,
                            cantidad=cantidad,
                            precio_unit=producto.precio_venta,
                            porcentaje_desc=fila["porcentaje"],
                            sub_total=sub_total,
                            descuento_monto=monto,
                            precio_total=total,
                            nombre_producto=producto.nombre,
                            cod_producto=producto.cod_producto,
                            tipo_producto=producto.tipo_producto,
                            fecha_expiracion_lote=vencimiento,
                        )
                    )

            subtotal = sum(item.sub_total for item in items)
            descuento_total = sum(item.descuento_monto for item in items)
            reserva = Reserva(
                cod_reserva=siguiente_codigo(Reserva, "RVA"),
                cliente=enlace.cliente,
                subtotal=subtotal,
                descuento_total=descuento_total,
                precio_total=subtotal - descuento_total,
                fecha_hora_reservado=fecha_hora,
                estado=Reserva.Estado.PENDIENTE,
            )
            reserva.full_clean()
            reserva.save()
            for item in items:
                item.reserva = reserva
                item.full_clean()
                item.save()

            enlace.fecha_hora_uso = fecha_hora
            enlace.save(update_fields=["fecha_hora_uso"])
            # El log, junto con la reserva: si falla, no se registra nada.
            registrar_nueva_reserva(reserva, enlace, enlace_antes)
        return reserva


def oferta_del_descuento(descuento, fecha, bloquear=False):
    """
    Los productos del descuento que se pueden reservar en la fecha, ordenados
    por nombre: ninguno si el descuento no se aplica. No cuentan los dados de
    baja, los que no tienen precio de venta ni los que no tienen unidades
    disponibles.

    Cada uno, como un diccionario con el producto, el porcentaje del
    descuento, lo disponible y los lotes, como pares (vencimiento, unidades)
    del que vence primero al último (vacío en un plazo).

    Lo reservado se aparta: en un plazo, lo disponible es el stock menos las
    unidades reservadas. En una expiración, cada lote dentro de la
    anticipación ofrece sus unidades menos las reservadas de ese lote (un lote
    sin unidades libres no se ofrece), y lo disponible es la suma de esos
    lotes, pero nunca más que el stock menos todo lo reservado: las reservas
    por plazo no ocupan un lote, pero sí el stock.

    Con bloquear, bloquea los productos (en el orden de su id, para no trabarse
    con otra operación que bloquee los mismos) antes de leer su stock y sus
    lotes.
    """
    if descuento is None or not descuento.aplica_en(fecha):
        return []
    es_plazo = isinstance(descuento, DescPorPlazo)
    if es_plazo:
        ids = list(descuento.productos.values_list("pk", flat=True))
    else:
        ids = [descuento.producto_id]
    productos = Producto.objects.filter(pk__in=ids, baja=False).order_by("pk")
    if bloquear:
        productos = productos.select_for_update()

    oferta = []
    for producto in productos:
        # Lo libre: sin lo reservado ni lo que está en un cobro pendiente.
        libre = producto.cant_stock - unidades_reservadas(producto) - unidades_en_cobro(producto)
        if es_plazo:
            lotes = []
            disponible = libre
        else:
            reservadas = unidades_reservadas_por_lote(producto)
            for vence, unidades in unidades_en_cobro_por_lote(producto).items():
                reservadas[vence] = reservadas.get(vence, 0) + unidades
            lotes = []
            for vencimiento, unidades in sorted(descuento.lotes_en_anticipacion(fecha).items()):
                libres_del_lote = unidades - reservadas.get(vencimiento, 0)
                if libres_del_lote > 0:
                    lotes.append((vencimiento, libres_del_lote))
            disponible = min(sum((unidades for _, unidades in lotes), Decimal("0")), libre)
        if producto.precio_venta > 0 and disponible > 0:
            oferta.append(
                {
                    "producto": producto,
                    "porcentaje": descuento.porcentaje_desc,
                    "disponible": disponible,
                    "lotes": lotes,
                }
            )
    return sorted(oferta, key=lambda fila: (fila["producto"].nombre, fila["producto"].pk))


def por_peso(producto):
    """Las unidades sueltas de un fraccionado medido por peso se venden por kilo."""
    return producto.tipo_producto == "Fraccionado" and producto.tipo_medicion == "Peso"


def disponible_texto(fila):
    """Lo disponible como se lee: 12, o 37,5 kg si se vende por peso."""
    if por_peso(fila["producto"]):
        return f"{formatear_decimal(fila['disponible'])} kg"
    return str(int(fila["disponible"]))


def repartir_en_lotes(fila, cantidad):
    """
    Las partes de la cantidad, como pares (cantidad, vencimiento del lote): en
    un plazo, una sola, sin lote; en una expiración, una por lote, desde el que
    vence primero.
    """
    if not fila["lotes"]:
        return [(cantidad, None)]
    partes = []
    resto = cantidad
    for vencimiento, unidades in fila["lotes"]:
        if resto <= 0:
            break
        parte = min(resto, unidades)
        partes.append((parte, vencimiento))
        resto -= parte
    return partes


def importes(precio, cantidad, porcentaje):
    """
    Los importes de un item, como en la venta: el subtotal (precio × cantidad)
    y el descuento (subtotal × porcentaje / 100), cada uno redondeado a
    centavos (la mitad sube), y el total (subtotal − descuento).
    """
    sub_total = (precio * cantidad).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    monto = (sub_total * porcentaje / 100).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    return sub_total, monto, sub_total - monto
