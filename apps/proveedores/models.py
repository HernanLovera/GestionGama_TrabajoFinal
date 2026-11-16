"""
Modelos del módulo de Proveedores — Gestión Gama.

El proveedor de la ferretería, con las reglas de sus datos y sus operaciones:
el alta, la modificación, sus consultas pendientes y la baja, que es lógica
(conserva sus datos y su historial). Las consultas de disponibilidad, con la
respuesta de cada proveedor consultado y sus items. Y el catálogo de precios
de cada proveedor, con sus items y los archivos de los que salió. La consulta
manual se registra con su operación; los correos a los proveedores salen
después, en segundo plano (tasks.py).

Nada de esto se borra si otro dato lo usa: la baja siempre es lógica.
"""

import hashlib
import os
import secrets
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import (
    EmailValidator,
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import IntegrityError, models, transaction
from django.db.models import F, Q
from django.db.models.functions import Lower
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import validar_codigo
from apps.pedidos.servicios import pedidos_pendientes_del_proveedor

from .catalogo import leer_catalogo

# Lo que dura una consulta de disponibilidad: a las 48 horas de creada vence.
PLAZO_DE_LA_CONSULTA = timedelta(hours=48)


# ############################################################################
# PROVEEDOR
# ############################################################################


class Proveedor(models.Model):
    """
    Proveedor de la ferretería. El correo lo identifica: no puede haber dos
    proveedores con el mismo correo, sin distinguir mayúsculas, aunque uno esté
    dado de baja. El nombre, el teléfono y la dirección pueden repetirse; el
    teléfono y la dirección son opcionales y, sin dato, quedan vacíos.
    """

    nombre_proveedor = models.CharField(
        "nombre",
        max_length=50,
        error_messages={
            "blank": "El nombre es obligatorio.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
        },
    )
    # El dominio tiene que tener su extensión: no se admite "localhost" ni una
    # dirección IP entre corchetes.
    correo_proveedor = models.CharField(
        "correo electrónico",
        max_length=80,
        validators=[EmailValidator(allowlist=[]), RegexValidator(r"@\[", inverse_match=True)],
        error_messages={
            "blank": "El correo es obligatorio.",
            "max_length": "El correo no puede superar los 80 caracteres.",
            "invalid": "El correo debe tener el formato nombre@dominio.extensión.",
        },
    )
    telefono_proveedor = models.CharField(
        "teléfono",
        max_length=20,
        blank=True,
        validators=[RegexValidator(r"\A[0-9]{10,15}\Z")],
        error_messages={
            "invalid": "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
        },
    )
    direccion_proveedor = models.CharField(
        "dirección",
        max_length=80,
        blank=True,
        error_messages={"max_length": "La dirección no puede superar los 80 caracteres."},
    )
    baja = models.BooleanField("dado de baja", default=False)

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        constraints = [
            models.UniqueConstraint(Lower("correo_proveedor"), name="proveedor_correo_unico"),
        ]

    def __str__(self):
        return self.nombre_proveedor

    def clean_fields(self, exclude=None):
        """
        Controla las reglas de cada dato. En el teléfono, el formato ya limita
        el largo: si el formato falla, no se informa además el tope de la
        columna, que tiene el mensaje genérico de Django.
        """
        try:
            super().clean_fields(exclude=exclude)
        except ValidationError as error:
            errores = error.error_dict
            lista = errores.get("telefono_proveedor", [])
            if any(e.code != "max_length" for e in lista):
                errores["telefono_proveedor"] = [e for e in lista if e.code != "max_length"]
            raise ValidationError(errores)

    def validate_constraints(self, exclude=None):
        """
        La unicidad del correo la controla una restricción de la base, que lo
        compara en minúsculas; Django la informaría como error general. Se
        informa en el correo, nombrando al proveedor que ya lo tiene y aclarando
        si está dado de baja.
        """
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as error:
            existente = (
                type(self)
                .objects.filter(correo_proveedor__iexact=self.correo_proveedor)
                .exclude(pk=self.pk)
                .first()
            )
            if existente is None:
                raise
            dado_de_baja = " (dado de baja)" if existente.baja else ""
            raise ValidationError(
                {
                    "correo_proveedor": (
                        f'Ya existe un proveedor con ese correo: "{existente}"{dado_de_baja}.'
                    )
                }
            ) from error

    @classmethod
    def crear(cls, nombre, correo, direccion, telefono, archivo=None, responsable=None):
        """
        Registra un proveedor activo con esos datos, sin los espacios de los
        extremos, y lo devuelve. Si algún dato es inválido, informa todos los
        errores juntos, cada uno en su dato, y no registra nada.

        Con el archivo de su catálogo, lo carga en la misma operación: si el
        catálogo se rechaza, tampoco se registra el proveedor. `responsable` es
        quien hace el alta, para el anuncio del catálogo.

        Si otro alta con el mismo correo se registró mientras tanto, la base lo
        rechaza: se vuelve a validar, para informar el error del correo repetido.
        """
        proveedor = cls(
            nombre_proveedor=nombre.strip(),
            correo_proveedor=correo.strip(),
            direccion_proveedor=direccion.strip(),
            telefono_proveedor=telefono.strip(),
        )
        proveedor.full_clean()
        try:
            with transaction.atomic():
                proveedor.save()
                if archivo is not None:
                    proveedor.cargar_catalogo(archivo, responsable=responsable)
        except IntegrityError:
            proveedor.full_clean()
            raise
        return proveedor

    def modificar(self, nombre, direccion, telefono, archivo=None, responsable=None):
        """
        Modifica el nombre, la dirección y el teléfono, sin los espacios de los
        extremos, y devuelve el proveedor. El correo no se modifica. Con el
        archivo de un catálogo, lo carga en la misma operación: si se rechaza,
        no cambia nada.

        Se hace con el proveedor bloqueado y releído, para que una baja
        simultánea no se pierda: un proveedor dado de baja no se modifica. Si
        algún dato es inválido, no cambia nada.
        """
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                self.controlar_estado()
                self.nombre_proveedor = nombre.strip()
                self.direccion_proveedor = direccion.strip()
                self.telefono_proveedor = telefono.strip()
                self.full_clean()
                self.save(
                    update_fields=["nombre_proveedor", "direccion_proveedor", "telefono_proveedor"]
                )
                if archivo is not None:
                    self.cargar_catalogo(archivo, responsable=responsable)
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    # ------------------------------------------------------------------ catálogo

    def resumen_catalogo(self, filas):
        """
        Qué cambiaría en el catálogo del proveedor con estos productos (los que
        devuelve leer_catalogo), sin cambiar nada: el total de productos, los
        códigos nuevos, los que cambian de precio y los que ya no están
        (ordenados), y si no tiene ningún cambio.
        """
        actuales = {}
        catalogo = CatalogoPrecios.objects.filter(proveedor=self).first() if self.pk else None
        if catalogo is not None:
            actuales = {
                item.cod_producto: (item.nombre_producto, item.precio_compra)
                for item in catalogo.items.all()
            }
        nuevos = {codigo: (nombre, precio) for codigo, nombre, precio in filas}
        return {
            "total": len(nuevos),
            "nuevos": sorted(set(nuevos) - set(actuales)),
            "cambiados": sorted(
                codigo
                for codigo in set(nuevos) & set(actuales)
                if nuevos[codigo][1] != actuales[codigo][1]
            ),
            "quitados": sorted(set(actuales) - set(nuevos)),
            "sin_cambios": catalogo is not None and nuevos == actuales,
        }

    def cargar_catalogo(self, archivo, responsable=None):
        """
        Lee el catálogo del archivo y lo deja como el catálogo del proveedor:
        agrega los productos nuevos, actualiza el precio y el nombre de los que
        ya estaban y quita los que ya no vienen (el proveedor envía el catálogo
        completo). Guarda el archivo, con su nombre original, su huella y la
        fecha y hora, como el más reciente, y anuncia la actualización.

        Si el archivo se rechaza, no cambia nada. Si no trae ningún cambio, no
        se guarda ni se anuncia. Devuelve el resumen (resumen_catalogo).
        """
        filas = leer_catalogo(archivo)
        archivo.seek(0)
        contenido = archivo.read()
        nombre_archivo = os.path.basename(archivo.name)
        with transaction.atomic():
            resumen = self.resumen_catalogo(filas)
            if resumen["sin_cambios"]:
                return resumen
            catalogo, _ = CatalogoPrecios.objects.get_or_create(proveedor=self)
            nuevos = {codigo: (nombre, precio) for codigo, nombre, precio in filas}
            catalogo.items.filter(cod_producto__in=resumen["quitados"]).delete()
            actualizados = []
            for item in catalogo.items.all():
                nombre, precio = nuevos[item.cod_producto]
                if (item.nombre_producto, item.precio_compra) != (nombre, precio):
                    item.nombre_producto, item.precio_compra = nombre, precio
                    actualizados.append(item)
            ItemCatalogoPrecios.objects.bulk_update(
                actualizados, ["nombre_producto", "precio_compra"]
            )
            ItemCatalogoPrecios.objects.bulk_create(
                ItemCatalogoPrecios(
                    catalogo=catalogo,
                    cod_producto=codigo,
                    nombre_producto=nuevos[codigo][0],
                    precio_compra=nuevos[codigo][1],
                )
                for codigo in resumen["nuevos"]
            )
            ArchivoExcel.objects.filter(proveedor=self, mas_reciente=True).update(
                mas_reciente=False
            )
            ArchivoExcel.objects.create(
                proveedor=self,
                archivo=ContentFile(contenido, name=nombre_archivo),
                nombre_archivo=nombre_archivo[:100],
                hash_sha256=hashlib.sha256(contenido).hexdigest(),
                fecha_subida=timezone.now(),
                mas_reciente=True,
            )
        operacion_realizada.send_robust(
            sender=None,
            usuario=responsable,
            operacion="Actualización de catálogo",
            detalle=f"{self.nombre_proveedor}: {detalle_de_la_actualizacion(resumen)}",
            exito=True,
            error=None,
        )
        return resumen

    def consultas_pendientes(self):
        """
        Las consultas de disponibilidad pendientes en las que participa el
        proveedor, aunque ya haya respondido, ordenadas por código.
        """
        return Consulta.objects.filter(
            respuestas__proveedor=self, estado=Consulta.Estado.PENDIENTE
        ).order_by("cod_consulta")

    def controlar_estado(self, para_la_baja=False):
        """
        Controla que se pueda operar sobre el proveedor: que no esté dado de
        baja y, para darlo de baja, que no tenga pedidos ni consultas de
        disponibilidad pendientes, que se informan (primero los pedidos). Si no
        se puede, lanza el error con el mensaje para el usuario.
        """
        if self.baja:
            raise ValidationError("El proveedor ya está dado de baja.")
        if para_la_baja:
            pendientes = list(pedidos_pendientes_del_proveedor(self))
            pendientes += [consulta.cod_consulta for consulta in self.consultas_pendientes()]
            if pendientes:
                raise ValidationError(
                    "El proveedor tiene pedidos o consultas de disponibilidad pendientes: "
                    f"{', '.join(pendientes)}."
                )

    def dar_baja(self):
        """
        Da de baja al proveedor, de forma lógica: conserva sus datos y su
        historial de consultas, catálogos y pedidos. No se da de baja si ya lo
        está o si tiene pedidos o consultas pendientes, que se informan.

        Se hace con el proveedor bloqueado y releído, para que dos operaciones
        simultáneas sobre el mismo proveedor se hagan de a una.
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


def detalle_de_la_actualizacion(resumen):
    """
    Lo que cambió en un catálogo, para el anuncio: "2 nuevos (TOR003, TOR004),
    1 con el precio cambiado (TOR001), 1 que ya no está (TOR002)", sin las
    partes que no pasaron.
    """
    partes = []
    if resumen["nuevos"]:
        cantidad = len(resumen["nuevos"])
        partes.append(
            f"{cantidad} nuevo{'s' if cantidad != 1 else ''} ({', '.join(resumen['nuevos'])})"
        )
    if resumen["cambiados"]:
        partes.append(
            f"{len(resumen['cambiados'])} con el precio cambiado "
            f"({', '.join(resumen['cambiados'])})"
        )
    if resumen["quitados"]:
        cantidad = len(resumen["quitados"])
        ya_no = "que ya no está" if cantidad == 1 else "que ya no están"
        partes.append(f"{cantidad} {ya_no} ({', '.join(resumen['quitados'])})")
    return ", ".join(partes) if partes else "sin cambios de precios ni de productos"


# ############################################################################
# CONSULTA DE DISPONIBILIDAD
# ############################################################################


class Consulta(models.Model):
    """
    Consulta de disponibilidad a uno o más proveedores. La manual la hace un
    usuario, con un mensaje para el correo; la automática la inicia el sistema
    cuando un producto queda por debajo de su umbral, sin usuario ni mensaje.
    Vence a las 48 horas de creada. Es errónea si el correo no le llegó a
    ningún proveedor.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        FINALIZADA = "Finalizada", "Finalizada"
        ERRONEA = "Errónea", "Errónea"

    cod_consulta = models.CharField(
        "código",
        max_length=30,
        unique=True,
        validators=[RegexValidator(r"\ACON-[0-9]{8}\Z", "El código debe ser CON- y ocho dígitos.")],
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="consultas",
        verbose_name="usuario",
    )
    es_automatica = models.BooleanField("automática", default=False)
    fecha_hora_creacion = models.DateTimeField("fecha y hora de creación")
    fecha_hora_expiracion = models.DateTimeField("fecha y hora de vencimiento")
    mensaje = models.CharField(
        "mensaje",
        max_length=200,
        blank=True,
        error_messages={"max_length": "El mensaje no puede superar los 200 caracteres."},
    )
    estado = models.CharField("estado", max_length=20, choices=Estado.choices)

    class Meta:
        verbose_name = "Consulta de disponibilidad"
        verbose_name_plural = "Consultas de disponibilidad"
        constraints = [
            models.CheckConstraint(
                condition=Q(estado__in=["Pendiente", "Finalizada", "Errónea"]),
                name="consulta_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(cod_consulta__regex=r"^CON-[0-9]{8}$"),
                name="consulta_codigo_con_formato",
            ),
            models.CheckConstraint(
                condition=Q(es_automatica=True) | Q(usuario__isnull=False),
                name="consulta_manual_con_usuario",
            ),
            models.CheckConstraint(
                condition=Q(es_automatica=True, mensaje="")
                | (Q(es_automatica=False) & ~Q(mensaje="")),
                name="consulta_mensaje_segun_el_tipo",
            ),
            models.CheckConstraint(
                condition=Q(fecha_hora_expiracion=F("fecha_hora_creacion") + PLAZO_DE_LA_CONSULTA),
                name="consulta_vence_a_las_48_horas",
            ),
        ]

    def __str__(self):
        return self.cod_consulta

    def clean(self):
        """
        La manual tiene usuario y mensaje; la automática no tiene mensaje. Vence
        a las 48 horas de creada.
        """
        errores = {}
        if self.es_automatica:
            if self.mensaje:
                errores["mensaje"] = "Una consulta automática no tiene mensaje."
        else:
            if self.usuario_id is None:
                errores["usuario"] = "Una consulta manual tiene el usuario que la hizo."
            if not self.mensaje:
                errores["mensaje"] = "El mensaje es obligatorio."
        fechas = (self.fecha_hora_creacion, self.fecha_hora_expiracion)
        if None not in fechas and fechas[1] != fechas[0] + PLAZO_DE_LA_CONSULTA:
            errores["fecha_hora_expiracion"] = "La consulta vence a las 48 horas de creada."
        if errores:
            raise ValidationError(errores)

    @classmethod
    def consultar(cls, usuario, proveedores, productos, mensaje):
        """
        Registra la consulta de disponibilidad manual del usuario a esos
        proveedores, con esos productos y cantidades (pares de producto
        empaquetado y cantidad, en el orden de la lista) y el mensaje. Al
        terminar de guardarla, pide la tarea que les manda los correos.

        Todo en una transacción corta, con los proveedores y los productos
        bloqueados y releídos: una venta o la baja de un producto esperan a que
        termine, y si mientras tanto otro dio de baja un proveedor o un
        producto, no se registra nada ("El proveedor no existe." o "El
        producto no existe.").

        Cada respuesta se crea sin enviar, con la huella de un código al azar
        que nunca se envía: el código del enlace lo genera la tarea, justo
        antes de mandar el correo, para que no pase por el intermediario de
        las tareas. Devuelve la consulta.
        """
        from apps.inventario.models import ProductoEmpaquetado
        from apps.ventas.models import siguiente_codigo

        from .tasks import enviar_correos_de_consulta

        with transaction.atomic():
            activos = {
                proveedor.pk: proveedor
                for proveedor in Proveedor.objects.select_for_update()
                .filter(pk__in=[proveedor.pk for proveedor in proveedores])
                .order_by("pk")
            }
            if any(activos.get(p.pk) is None or activos[p.pk].baja for p in proveedores):
                raise ValidationError("El proveedor no existe.")
            vigentes = {
                producto.pk: producto
                for producto in ProductoEmpaquetado.objects.select_for_update()
                .filter(pk__in=[producto.pk for producto, _ in productos])
                .order_by("pk")
            }
            if any(vigentes.get(p.pk) is None or vigentes[p.pk].baja for p, _ in productos):
                raise ValidationError("El producto no existe.")

            ahora = timezone.now()
            consulta = cls(
                cod_consulta=siguiente_codigo(cls, "CON"),
                usuario=usuario,
                es_automatica=False,
                fecha_hora_creacion=ahora,
                fecha_hora_expiracion=ahora + PLAZO_DE_LA_CONSULTA,
                mensaje=mensaje.strip(),
                estado=cls.Estado.PENDIENTE,
            )
            consulta.full_clean()
            consulta.save()
            for proveedor in proveedores:
                respuesta = RespuestaProveedor(
                    proveedor=activos[proveedor.pk],
                    consulta=consulta,
                    estado=RespuestaProveedor.Estado.PENDIENTE,
                    codigo_enlace=hashlib.sha256(secrets.token_urlsafe(32).encode()).hexdigest(),
                    enviado=False,
                )
                respuesta.full_clean()
                respuesta.save()
                for producto, cantidad in productos:
                    item = ItemConsulta(
                        respuesta=respuesta,
                        producto=vigentes[producto.pk],
                        cant_solicitada=cantidad,
                    )
                    item.full_clean()
                    item.save()
            # robust: si no se puede pedir la tarea (el intermediario no
            # responde), la consulta queda registrada y el error, en el log.
            transaction.on_commit(
                lambda: enviar_correos_de_consulta.delay(consulta.pk), robust=True
            )
        return consulta


class RespuestaProveedor(models.Model):
    """
    La respuesta de un proveedor consultado: el enlace que recibió por correo
    (la base guarda la huella SHA-256 de su código), si el correo salió, y,
    cuando responde, la fecha y hora y el precio total de lo que tiene
    disponible. Sin nada disponible, queda sin precio: sin oferta.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        RESPONDIDA = "Respondida", "Respondida"

    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="respuestas",
        verbose_name="proveedor",
    )
    consulta = models.ForeignKey(
        Consulta,
        on_delete=models.PROTECT,
        related_name="respuestas",
        verbose_name="consulta",
    )
    precio_total_consulta = models.DecimalField(
        "precio total",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0, "El precio total no puede ser negativo.")],
    )
    estado = models.CharField("estado", max_length=20, choices=Estado.choices)
    codigo_enlace = models.CharField("huella del código", max_length=64, unique=True)
    enviado = models.BooleanField("enviado", default=False)
    fecha_hora_respuesta = models.DateTimeField(
        "fecha y hora de la respuesta", null=True, blank=True
    )

    class Meta:
        verbose_name = "Respuesta de proveedor"
        verbose_name_plural = "Respuestas de proveedores"
        constraints = [
            models.UniqueConstraint(
                fields=["proveedor", "consulta"], name="respuesta_un_proveedor_por_consulta"
            ),
            models.CheckConstraint(
                condition=Q(estado__in=["Pendiente", "Respondida"]),
                name="respuesta_estado_valido",
            ),
            models.CheckConstraint(
                condition=Q(precio_total_consulta__gte=0),
                name="respuesta_precio_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(estado="Respondida", fecha_hora_respuesta__isnull=False)
                | Q(
                    estado="Pendiente",
                    fecha_hora_respuesta__isnull=True,
                    precio_total_consulta__isnull=True,
                ),
                name="respuesta_datos_segun_el_estado",
            ),
        ]

    def __str__(self):
        return f"{self.consulta} — {self.proveedor}"

    def clean(self):
        """La respondida tiene su fecha y hora; la pendiente, ni fecha ni precio."""
        errores = {}
        if self.estado == self.Estado.RESPONDIDA and self.fecha_hora_respuesta is None:
            errores["fecha_hora_respuesta"] = "Una respuesta respondida tiene su fecha y hora."
        if self.estado == self.Estado.PENDIENTE:
            if self.fecha_hora_respuesta is not None:
                errores["fecha_hora_respuesta"] = "Una respuesta pendiente no tiene fecha y hora."
            if self.precio_total_consulta is not None:
                errores["precio_total_consulta"] = "Una respuesta pendiente no tiene precio total."
        if errores:
            raise ValidationError(errores)


class ItemConsulta(models.Model):
    """
    Un producto empaquetado consultado a un proveedor, con la cantidad que se
    le pide. Cuando responde: si lo tiene disponible, con su precio unitario y
    su precio total; si no, sin precios.
    """

    respuesta = models.ForeignKey(
        RespuestaProveedor,
        on_delete=models.PROTECT,
        related_name="items",
        verbose_name="respuesta",
    )
    producto = models.ForeignKey(
        "inventario.ProductoEmpaquetado",
        on_delete=models.PROTECT,
        related_name="items_consulta",
        verbose_name="producto",
    )
    cant_solicitada = models.IntegerField(
        "cantidad solicitada",
        validators=[
            MinValueValidator(1, "La cantidad debe ser mayor a 0."),
            MaxValueValidator(100000, "La cantidad no puede superar 100.000."),
        ],
    )
    precio_unit = models.DecimalField(
        "precio unitario",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.01"), "El precio debe ser mayor a 0.")],
    )
    precio_total = models.DecimalField(
        "precio total",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.01"), "El precio debe ser mayor a 0.")],
    )
    hay_disponible = models.BooleanField("hay disponible", null=True, blank=True)

    class Meta:
        verbose_name = "Item de consulta"
        verbose_name_plural = "Items de consulta"
        constraints = [
            models.UniqueConstraint(
                fields=["respuesta", "producto"], name="item_consulta_un_producto_por_respuesta"
            ),
            models.CheckConstraint(
                condition=Q(cant_solicitada__gt=0),
                name="item_consulta_cantidad_positiva",
            ),
            models.CheckConstraint(
                condition=Q(cant_solicitada__lte=100000),
                name="item_consulta_cantidad_maxima",
            ),
            # Cada dato se pide no vacío antes de compararlo: en la base, una
            # comparación con un dato vacío no es ni verdadera ni falsa, y la
            # restricción la dejaría pasar.
            models.CheckConstraint(
                condition=Q(
                    hay_disponible__isnull=False,
                    hay_disponible=True,
                    precio_unit__isnull=False,
                    precio_total__isnull=False,
                    precio_unit__gt=0,
                    precio_total__gt=0,
                )
                | (
                    (Q(hay_disponible=False) | Q(hay_disponible__isnull=True))
                    & Q(precio_unit__isnull=True, precio_total__isnull=True)
                ),
                name="item_consulta_precios_segun_disponibilidad",
            ),
        ]

    def __str__(self):
        return f"{self.respuesta} — {self.producto}"

    def clean(self):
        """
        Disponible: con los dos precios. Sin responder o no disponible: sin
        precios.
        """
        errores = {}
        precios = {"precio_unit": self.precio_unit, "precio_total": self.precio_total}
        for campo, precio in precios.items():
            if self.hay_disponible is True and precio is None:
                errores[campo] = "El precio es obligatorio si el producto está disponible."
            elif self.hay_disponible is False and precio is not None:
                errores[campo] = "Un producto no disponible no tiene precio."
            elif self.hay_disponible is None and precio is not None:
                errores[campo] = "Un producto sin responder no tiene precio."
        if errores:
            raise ValidationError(errores)


# ############################################################################
# CATÁLOGO DE PRECIOS
# ############################################################################


class CatalogoPrecios(models.Model):
    """
    El catálogo de precios de un proveedor: uno por proveedor, creado con su
    primer archivo.
    """

    proveedor = models.OneToOneField(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="catalogo",
        verbose_name="proveedor",
    )

    class Meta:
        verbose_name = "Catálogo de precios"
        verbose_name_plural = "Catálogos de precios"

    def __str__(self):
        return f"Catálogo de {self.proveedor}"


class ItemCatalogoPrecios(models.Model):
    """
    Un producto del catálogo de un proveedor, con su precio de compra. Se
    relaciona con el inventario por el código: el del fabricante, el mismo que
    tiene el producto en el inventario, si está.
    """

    catalogo = models.ForeignKey(
        CatalogoPrecios,
        on_delete=models.PROTECT,
        related_name="items",
        verbose_name="catálogo",
    )
    # Como en el inventario: letras mayúsculas y números, para reconocer el producto.
    cod_producto = models.CharField(
        "código del producto", max_length=20, validators=[validar_codigo]
    )
    nombre_producto = models.CharField("nombre del producto", max_length=300, blank=True)
    precio_compra = models.DecimalField(
        "precio de compra",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0, "El precio no puede ser negativo.")],
    )

    class Meta:
        verbose_name = "Item de catálogo"
        verbose_name_plural = "Items de catálogo"
        constraints = [
            models.UniqueConstraint(
                fields=["catalogo", "cod_producto"], name="item_catalogo_codigo_unico"
            ),
            models.CheckConstraint(
                condition=Q(precio_compra__gte=0),
                name="item_catalogo_precio_no_negativo",
            ),
        ]

    def __str__(self):
        return f"{self.cod_producto} — {self.nombre_producto}"


class ArchivoExcel(models.Model):
    """
    Un archivo de catálogo (.xlsx o .csv) recibido de un proveedor, guardado con
    su nombre original, la huella SHA-256 de su contenido y la fecha y hora de
    subida. Un proveedor tiene un solo archivo más reciente.
    """

    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="archivos",
        verbose_name="proveedor",
    )
    archivo = models.FileField("archivo", upload_to="catalogos/", max_length=100)
    nombre_archivo = models.CharField("nombre del archivo", max_length=100)
    hash_sha256 = models.CharField("huella SHA-256", max_length=70)
    fecha_subida = models.DateTimeField("fecha y hora de subida")
    mas_reciente = models.BooleanField("más reciente", default=False)

    class Meta:
        verbose_name = "Archivo de catálogo"
        verbose_name_plural = "Archivos de catálogo"
        constraints = [
            models.UniqueConstraint(
                fields=["proveedor"],
                condition=Q(mas_reciente=True),
                name="archivo_un_mas_reciente_por_proveedor",
            ),
        ]

    def __str__(self):
        return self.nombre_archivo

    def clean(self):
        """
        La ruta del archivo tiene hasta 100 caracteres. El campo del archivo no
        lo controla solo: se controla acá.
        """
        if self.archivo and len(self.archivo.name) > 100:
            raise ValidationError(
                {"archivo": "La ruta del archivo no puede superar los 100 caracteres."}
            )
