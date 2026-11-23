"""
Modelo del módulo de Pedidos — Gestión Gama.

Un pedido de mercancía a un proveedor, con los productos que se le piden. Nace
pendiente y termina recibido (la mercancía llegó y se sumó al stock) o
rechazado (con su razón). Nada se borra: las relaciones protegen.
"""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.formats import number_format

from apps.auditoria.servicios import instancia

from .auditoria import registrar_pedido


class Pedido(models.Model):
    """
    Pedido de mercancía a un proveedor. El manual lo hace un usuario; el
    automático lo genera el sistema, sin usuario. Puede salir de una consulta de
    disponibilidad, que tiene a lo sumo un pedido.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        RECIBIDO = "Recibido", "Recibido"
        RECHAZADO = "Rechazado", "Rechazado"

    class Razon(models.TextChoices):
        PROVEEDOR = "El proveedor rechazó el pedido", "El proveedor rechazó el pedido"
        CANCELADO = "Cancelamos el pedido", "Cancelamos el pedido"
        MAL_ESTADO = "La mercancía estaba en mal estado", "La mercancía estaba en mal estado"
        OTRO = "Otro", "Otro"

    cod_pedido = models.CharField(
        "código",
        max_length=30,
        unique=True,
        # El código lo genera el sistema: el formato se controla solo como
        # protección, como en las consultas, las ventas y las reservas.
        validators=[RegexValidator(r"\APED-[0-9]{8}\Z", "El código debe ser PED- y ocho dígitos.")],
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="pedidos",
        verbose_name="usuario",
    )
    es_automatico = models.BooleanField("automático", default=False)
    proveedor = models.ForeignKey(
        "proveedores.Proveedor",
        on_delete=models.PROTECT,
        related_name="pedidos",
        verbose_name="proveedor",
    )
    estado_pedido = models.CharField("estado", max_length=20, choices=Estado.choices)
    fecha_hora_creacion = models.DateTimeField("fecha y hora de creación")
    fecha_hora_finalizacion = models.DateTimeField(
        "fecha y hora de finalización", null=True, blank=True
    )
    razon_rechazo = models.CharField(
        "razón del rechazo", max_length=40, choices=Razon.choices, blank=True
    )
    aclaracion_rechazo = models.CharField(
        "aclaración del rechazo",
        max_length=200,
        blank=True,
        error_messages={"max_length": "La aclaración no puede superar los 200 caracteres."},
    )
    consulta = models.OneToOneField(
        "proveedores.Consulta",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="pedido",
        verbose_name="consulta",
    )

    class Meta:
        verbose_name = "Pedido de mercancía"
        verbose_name_plural = "Pedidos de mercancía"
        constraints = [
            models.CheckConstraint(
                condition=Q(cod_pedido__regex=r"^PED-[0-9]{8}$"),
                name="pedido_codigo_valido",
            ),
            models.CheckConstraint(
                condition=Q(
                    razon_rechazo__in=[
                        "",
                        "El proveedor rechazó el pedido",
                        "Cancelamos el pedido",
                        "La mercancía estaba en mal estado",
                        "Otro",
                    ]
                ),
                name="pedido_razon_valida",
            ),
            # Pendiente: sin fecha de finalización ni razón. Recibido: con fecha y
            # sin razón. Rechazado: con fecha y razón. También controla que el
            # estado sea uno de los tres.
            models.CheckConstraint(
                condition=Q(
                    estado_pedido="Pendiente",
                    fecha_hora_finalizacion__isnull=True,
                    razon_rechazo="",
                )
                | Q(
                    estado_pedido="Recibido",
                    fecha_hora_finalizacion__isnull=False,
                    razon_rechazo="",
                )
                | Q(estado_pedido="Rechazado", fecha_hora_finalizacion__isnull=False)
                & ~Q(razon_rechazo=""),
                name="pedido_datos_segun_el_estado",
            ),
            models.CheckConstraint(
                condition=Q(aclaracion_rechazo="") | Q(estado_pedido="Rechazado"),
                name="pedido_aclaracion_solo_rechazado",
            ),
            # Sin usuario solo el automático.
            models.CheckConstraint(
                condition=Q(usuario__isnull=True, es_automatico=True)
                | Q(usuario__isnull=False, es_automatico=False),
                name="pedido_usuario_segun_automatico",
            ),
        ]

    def __str__(self):
        return self.cod_pedido

    def clean(self):
        """
        Controla que los datos correspondan al estado, cada error en su dato:
        un pendiente no tiene fecha de finalización ni razón; uno recibido tiene
        la fecha y no la razón; uno rechazado, la fecha y la razón. La aclaración
        es solo de un rechazado, y el usuario falta solo en el automático.
        """
        errores = {}
        finalizado = self.estado_pedido in (self.Estado.RECIBIDO, self.Estado.RECHAZADO)
        if self.estado_pedido == self.Estado.PENDIENTE and self.fecha_hora_finalizacion:
            errores["fecha_hora_finalizacion"] = (
                "Un pedido pendiente no tiene fecha de finalización."
            )
        if finalizado and self.fecha_hora_finalizacion is None:
            errores["fecha_hora_finalizacion"] = "Falta la fecha y hora de finalización."
        if self.estado_pedido == self.Estado.RECHAZADO and not self.razon_rechazo:
            errores["razon_rechazo"] = "Seleccione la razón del rechazo."
        if self.estado_pedido != self.Estado.RECHAZADO and self.razon_rechazo:
            errores["razon_rechazo"] = "Solo un pedido rechazado tiene razón del rechazo."
        if self.estado_pedido != self.Estado.RECHAZADO and self.aclaracion_rechazo:
            errores["aclaracion_rechazo"] = "Solo un pedido rechazado tiene aclaración."
        if (self.usuario_id is None) != self.es_automatico:
            errores["usuario"] = (
                "Un pedido automático no tiene usuario."
                if self.es_automatico
                else "Falta el usuario que hizo el pedido."
            )
        if errores:
            raise ValidationError(errores)

    @classmethod
    def realizar(cls, usuario, proveedor, productos):
        """
        Realiza el pedido manual del usuario al proveedor: lo registra pendiente,
        con el código siguiente, y le manda el correo al proveedor. `productos`
        son ternas de fila del catálogo del proveedor, cantidad y el precio que
        se le mostró al usuario (solo para saber si cambió: el precio del pedido
        sale del catálogo).

        Todo en una transacción, con el proveedor, las filas y sus productos
        bloqueados y releídos. Si el proveedor ya no está activo, no hay
        productos, una fila ya no se puede pedir o su precio no es el que se
        mostró, o una cantidad no se acepta, no registra nada. El correo sale
        antes de terminar la transacción: si no sale, se deshace todo (tampoco
        se gasta el código) y el error sigue de largo. Devuelve el pedido.
        """
        from apps.inventario.models import ProductoEmpaquetado
        from apps.proveedores.models import ItemCatalogoPrecios, Proveedor
        from apps.ventas.models import siguiente_codigo

        with transaction.atomic():
            vigente = Proveedor.objects.select_for_update().filter(pk=proveedor.pk).first()
            if vigente is None or vigente.baja:
                raise ValidationError("El proveedor no existe.")
            if not productos:
                raise ValidationError("Debe ingresar la cantidad de al menos un producto.")
            claves = [fila.pk for fila, _, _ in productos]
            filas = ItemCatalogoPrecios.objects.select_for_update().order_by("pk").in_bulk(claves)
            vinculados = {
                producto.cod_producto: producto
                for producto in ProductoEmpaquetado.objects.select_for_update()
                .filter(cod_producto__in=[fila.cod_producto for fila in filas.values()])
                .order_by("pk")
            }
            pedibles = set(
                ItemCatalogoPrecios.datos_para_pedido()
                .filter(pk__in=claves, catalogo__proveedor=vigente)
                .values_list("pk", flat=True)
            )
            for fila, _, precio in productos:
                if fila.pk not in pedibles or filas[fila.pk].precio_compra != precio:
                    raise ValidationError("El catálogo del proveedor cambió: revise el pedido.")

            pedido = cls(
                cod_pedido=siguiente_codigo(cls, "PED"),
                usuario=usuario,
                es_automatico=False,
                proveedor=vigente,
                estado_pedido=cls.Estado.PENDIENTE,
                fecha_hora_creacion=timezone.now(),
            )
            pedido.full_clean()
            pedido.save()
            lineas = []
            total = Decimal("0")
            for fila, cantidad, _ in productos:
                actual = filas[fila.pk]
                item = ItemPedido(
                    pedido=pedido,
                    producto=vinculados[actual.cod_producto],
                    cantidad=cantidad,
                    precio_total_compra=actual.precio_compra * cantidad,
                )
                item.full_clean()
                item.save()
                total += item.precio_total_compra
                unidades = "unidad" if cantidad == 1 else "unidades"
                lineas.append(
                    f"{actual.cod_prod_prov} {actual.nombre_producto}: {cantidad} {unidades} a "
                    f"$ {number_format(actual.precio_compra, 2, force_grouping=True)} = "
                    f"$ {number_format(item.precio_total_compra, 2, force_grouping=True)}"
                )

            cuerpo = "\n".join(
                [
                    f"Hola {vigente.nombre_proveedor}:",
                    "",
                    "Gama le realiza el siguiente pedido:",
                    *lineas,
                    "",
                    f"Total: $ {number_format(total, 2, force_grouping=True)}",
                    "",
                    "-Gama",
                ]
            )
            # El log antes del correo: si falla, no sale el correo.
            registrar_pedido(usuario, pedido)
            send_mail(
                f"Pedido de mercancía {pedido.cod_pedido}",
                cuerpo,
                None,
                [vigente.correo_proveedor],
            )
        return pedido

    @classmethod
    def realizar_desde_consulta(cls, usuario, respuesta, productos):
        """
        Realiza el pedido del usuario al proveedor de la respuesta, desde su
        consulta: con los productos que ofreció (la cantidad consultada y el
        precio total que respondió) y los que se agregaron de su catálogo, como
        ternas de fila, cantidad y precio mostrado (como en realizar). Sin
        usuario, el pedido es el automático de la reposición: lo hace el
        sistema.

        Todo en una transacción, con la consulta, las filas y sus productos
        bloqueados y releídos. La consulta tiene que seguir respondida (de una
        sale un solo pedido: queda finalizada y vinculada) y el proveedor tiene
        que haber ofrecido algo. El proveedor y los productos de la consulta no
        se controlan: mientras la consulta está respondida, no se pueden dar de
        baja. Cada fila agregada, como en realizar, y sin repetir un producto.
        El correo sale antes de terminar la transacción: si no sale, se deshace
        todo y el error sigue de largo. Devuelve el pedido.
        """
        from apps.inventario.models import ProductoEmpaquetado
        from apps.proveedores.models import Consulta, ItemCatalogoPrecios
        from apps.ventas.models import siguiente_codigo

        with transaction.atomic():
            consulta = Consulta.objects.select_for_update().get(pk=respuesta.consulta_id)
            if consulta.estado != Consulta.Estado.RESPONDIDA:
                raise ValidationError(
                    "Ya no se puede realizar un pedido de esta consulta: su estado ya no es "
                    "respondida."
                )
            proveedor = respuesta.proveedor
            ofrecidos = list(
                respuesta.items.filter(hay_disponible=True)
                .select_related("producto")
                .order_by("pk")
            )
            if not ofrecidos:
                raise ValidationError(
                    "Ese proveedor no tiene productos disponibles en esta consulta."
                )

            claves = [fila.pk for fila, _, _ in productos]
            filas = ItemCatalogoPrecios.objects.select_for_update().order_by("pk").in_bulk(claves)
            vinculados = {
                producto.cod_producto: producto
                for producto in ProductoEmpaquetado.objects.select_for_update()
                .filter(cod_producto__in=[fila.cod_producto for fila in filas.values()])
                .order_by("pk")
            }
            pedibles = set(
                ItemCatalogoPrecios.datos_para_pedido()
                .filter(pk__in=claves, catalogo__proveedor=proveedor)
                .values_list("pk", flat=True)
            )
            en_el_pedido = {item.producto.cod_producto for item in ofrecidos}
            for fila, _, precio in productos:
                if fila.pk not in pedibles or filas[fila.pk].precio_compra != precio:
                    raise ValidationError("El catálogo del proveedor cambió: revise el pedido.")
                if filas[fila.pk].cod_producto in en_el_pedido:
                    raise ValidationError("El producto ya está en la lista.")
                en_el_pedido.add(filas[fila.pk].cod_producto)

            pedido = cls(
                cod_pedido=siguiente_codigo(cls, "PED"),
                usuario=usuario,
                es_automatico=usuario is None,
                proveedor=proveedor,
                estado_pedido=cls.Estado.PENDIENTE,
                fecha_hora_creacion=timezone.now(),
                consulta=consulta,
            )
            pedido.full_clean()
            pedido.save()

            # En el correo, cada producto de la consulta con el código y el
            # nombre de su fila del catálogo del proveedor, si tiene una; si
            # no, solo con su nombre. El código del inventario no va.
            del_catalogo = {
                fila.cod_producto: fila
                for fila in ItemCatalogoPrecios.objects.filter(
                    catalogo__proveedor=proveedor,
                    cod_producto__in=[item.producto.cod_producto for item in ofrecidos],
                ).order_by("pk")
            }
            lineas = []
            total = Decimal("0")
            renglones = [
                (
                    item.producto,
                    item.cant_solicitada,
                    item.precio_unit,
                    item.precio_total,
                    del_catalogo.get(item.producto.cod_producto),
                )
                for item in ofrecidos
            ] + [
                (
                    vinculados[filas[fila.pk].cod_producto],
                    cantidad,
                    filas[fila.pk].precio_compra,
                    filas[fila.pk].precio_compra * cantidad,
                    filas[fila.pk],
                )
                for fila, cantidad, _ in productos
            ]
            for producto, cantidad, unitario, precio_total, fila in renglones:
                item = ItemPedido(
                    pedido=pedido,
                    producto=producto,
                    cantidad=cantidad,
                    precio_total_compra=precio_total,
                )
                item.full_clean()
                item.save()
                total += precio_total
                nombre = f"{fila.cod_prod_prov} {fila.nombre_producto}" if fila else producto.nombre
                unidades = "unidad" if cantidad == 1 else "unidades"
                lineas.append(
                    f"{nombre}: {cantidad} {unidades} a "
                    f"$ {number_format(unitario, 2, force_grouping=True)} = "
                    f"$ {number_format(precio_total, 2, force_grouping=True)}"
                )

            antes_de_la_consulta = instancia(consulta)
            consulta.estado = Consulta.Estado.FINALIZADA
            consulta.save(update_fields=["estado"])

            cuerpo = "\n".join(
                [
                    f"Hola {proveedor.nombre_proveedor}:",
                    "",
                    "Gama le realiza el siguiente pedido:",
                    *lineas,
                    "",
                    f"Total: $ {number_format(total, 2, force_grouping=True)}",
                    f"Según su respuesta a la consulta {consulta.cod_consulta}.",
                    "",
                    "-Gama",
                ]
            )
            # El log antes del correo: si falla, no sale el correo.
            registrar_pedido(usuario, pedido, consulta, antes_de_la_consulta)
            send_mail(
                f"Pedido de mercancía {pedido.cod_pedido}",
                cuerpo,
                None,
                [proveedor.correo_proveedor],
            )
        return pedido

    def recibir(self):
        """
        Confirma la llegada: el pedido pasa a recibido, con la fecha y hora de
        finalización, y la cantidad de cada producto se suma a su stock (lo que
        recalcula su estado). En los productos que vencen, las unidades nuevas
        quedan por cargar en lotes: la carga la pide la pantalla.

        Con el pedido bloqueado y releído: solo se recibe uno pendiente, una sola
        vez. Todo o nada: si falla la suma de un producto, no cambia nada.
        Devuelve el pedido.
        """
        with transaction.atomic():
            pedido = type(self).objects.select_for_update().get(pk=self.pk)
            if pedido.estado_pedido != self.Estado.PENDIENTE:
                raise ValidationError("El pedido ya no está pendiente.")
            for item in pedido.items.select_related("producto").order_by("pk"):
                item.producto.aumentar_stock(item.cantidad)
            pedido.estado_pedido = self.Estado.RECIBIDO
            pedido.fecha_hora_finalizacion = timezone.now()
            pedido.full_clean()
            pedido.save()
        self.refresh_from_db()
        return self

    def rechazar(self, razon, aclaracion=""):
        """
        Confirma el rechazo: el pedido pasa a rechazado, con la fecha y hora de
        finalización, la razón (una de las cuatro, obligatoria) y la aclaración
        opcional, sin los espacios de los extremos. El stock no cambia.

        Con el pedido bloqueado y releído: solo se rechaza uno pendiente. Si un
        dato no se acepta, no cambia nada. Devuelve el pedido.
        """
        with transaction.atomic():
            pedido = type(self).objects.select_for_update().get(pk=self.pk)
            if pedido.estado_pedido != self.Estado.PENDIENTE:
                raise ValidationError("El pedido ya no está pendiente.")
            if razon not in self.Razon.values:
                raise ValidationError({"razon_rechazo": "Seleccione la razón del rechazo."})
            pedido.estado_pedido = self.Estado.RECHAZADO
            pedido.fecha_hora_finalizacion = timezone.now()
            pedido.razon_rechazo = razon
            pedido.aclaracion_rechazo = (aclaracion or "").strip()
            pedido.full_clean()
            pedido.save()
        self.refresh_from_db()
        return self


class ItemPedido(models.Model):
    """
    Un producto empaquetado del pedido, con la cantidad que se pide y lo que
    cuesta en total esa cantidad.
    """

    pedido = models.ForeignKey(
        Pedido, on_delete=models.PROTECT, related_name="items", verbose_name="pedido"
    )
    producto = models.ForeignKey(
        "inventario.ProductoEmpaquetado",
        on_delete=models.PROTECT,
        related_name="items_pedido",
        verbose_name="producto",
    )
    cantidad = models.IntegerField(
        "cantidad",
        validators=[
            MinValueValidator(1, "La cantidad debe ser al menos 1."),
            MaxValueValidator(100_000, "La cantidad no puede superar 100.000."),
        ],
    )
    precio_total_compra = models.DecimalField(
        "precio total de compra",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"), "El precio total debe ser mayor a 0.")],
        error_messages={
            "max_decimal_places": "El precio total admite hasta dos decimales.",
            "max_digits": "El precio total no puede superar 99.999.999,99.",
            "max_whole_digits": "El precio total no puede superar 99.999.999,99.",
        },
    )

    class Meta:
        verbose_name = "Producto del pedido"
        verbose_name_plural = "Productos del pedido"
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "producto"], name="item_pedido_producto_unico"
            ),
            models.CheckConstraint(
                condition=Q(cantidad__gte=1, cantidad__lte=100_000),
                name="item_pedido_cantidad_valida",
            ),
            models.CheckConstraint(
                condition=Q(precio_total_compra__gt=0),
                name="item_pedido_precio_positivo",
            ),
        ]

    def __str__(self):
        return f"{self.pedido} — {self.producto}"
