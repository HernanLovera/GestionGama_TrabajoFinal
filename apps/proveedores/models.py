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
import logging
import os
import secrets
from collections import Counter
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

from apps.auditoria.servicios import registrar_log
from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import validar_codigo
from apps.pedidos.servicios import pedidos_pendientes_del_proveedor, producto_en_pedido_pendiente

from .auditoria import de_la_consulta, de_la_respuesta, del_catalogo, filas_del_catalogo
from .catalogo import leer_catalogo, sin_tildes

registro = logging.getLogger(__name__)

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
    def crear(
        cls, nombre, correo, direccion, telefono, archivo=None, responsable=None, columnas=None
    ):
        """
        Registra un proveedor activo con esos datos, sin los espacios de los
        extremos, y lo devuelve. Si algún dato es inválido, informa todos los
        errores juntos, cada uno en su dato, y no registra nada.

        Con el archivo de su catálogo, lo carga en la misma operación: si el
        catálogo se rechaza, tampoco se registra el proveedor. `responsable` es
        quien hace el alta, para el anuncio del catálogo; `columnas`, las que
        eligió el usuario, si las eligió (cargar_catalogo).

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
                    proveedor.cargar_catalogo(archivo, responsable=responsable, columnas=columnas)
        except IntegrityError:
            proveedor.full_clean()
            raise
        return proveedor

    def modificar(self, nombre, direccion, telefono, archivo=None, responsable=None, columnas=None):
        """
        Modifica el nombre, la dirección y el teléfono, sin los espacios de los
        extremos, y devuelve el proveedor. El correo no se modifica. Con el
        archivo de un catálogo, lo carga en la misma operación (con las columnas
        elegidas, si las hay): si se rechaza, no cambia nada.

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
                    self.cargar_catalogo(archivo, responsable=responsable, columnas=columnas)
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    # ------------------------------------------------------------------ catálogo

    def resumen_catalogo(self, filas):
        """
        Qué cambiaría en el catálogo del proveedor con estos productos (los que
        devuelve leer_catalogo), sin cambiar nada.

        Las filas del archivo se comparan con las guardadas por el código del
        proveedor: las que ya estaban toman el precio nuevo y conservan su
        nombre (que pudo cambiarse a mano); las demás se agregan; las guardadas
        que no vienen se conservan. Las filas
        idénticas cuentan una vez y las que repiten el código con otros datos no
        se cargan. Una fila sin código del sistema toma el del producto activo
        del inventario con el mismo nombre (sin mayúsculas, tildes ni espacios
        de más), salvo que otra fila del catálogo tenga ese nombre o que no haya
        uno solo; las que ya lo tienen lo conservan.

        Devuelve: el total de productos del archivo, los códigos nuevos y los que
        cambian de precio (ordenados), si no tiene ningún cambio, las
        observaciones para el gerente y las filas que quedarían, como
        {código del proveedor: (nombre, precio, código del sistema)}.
        """
        from apps.inventario.models import Producto

        catalogo = CatalogoPrecios.objects.filter(proveedor=self).first() if self.pk else None
        actuales = {}
        if catalogo is not None:
            actuales = {
                item.cod_prod_prov: (item.nombre_producto, item.precio_compra, item.cod_producto)
                for item in catalogo.items.all()
            }

        # Las filas del archivo por código: las idénticas cuentan una vez.
        por_codigo = {}
        for codigo, nombre, precio in filas:
            por_codigo.setdefault(codigo, []).append((nombre, precio))
        observaciones = []
        recibidas = {}
        for codigo, datos in por_codigo.items():
            if len(set(datos)) == 1:
                recibidas[codigo] = datos[0]
            else:
                observaciones.append(
                    f'{codigo} "{datos[0][0]}": no se cargó, el código está repetido con '
                    "otros datos."
                )

        quedan = dict(actuales)
        nuevos, cambiados = [], []
        for codigo, (nombre, precio) in recibidas.items():
            if codigo in actuales:
                if precio != actuales[codigo][1]:
                    cambiados.append(codigo)
                quedan[codigo] = (actuales[codigo][0], precio, actuales[codigo][2])
            else:
                nuevos.append(codigo)
                quedan[codigo] = (nombre, precio, "")

        # El código del sistema de las filas que no lo tienen.
        en_el_archivo = Counter(sin_tildes(nombre) for nombre, _ in recibidas.values())
        en_el_catalogo = Counter(sin_tildes(nombre) for nombre, _, _ in quedan.values())
        del_inventario = {}
        for cod_producto, nombre in Producto.objects.filter(baja=False).values_list(
            "cod_producto", "nombre"
        ):
            del_inventario.setdefault(sin_tildes(nombre), []).append(cod_producto)
        usados = {cod for _, _, cod in quedan.values() if cod}
        vinculados = []
        for codigo in sorted(quedan):
            nombre, precio, cod_producto = quedan[codigo]
            if cod_producto:
                continue
            clave = sin_tildes(nombre)
            encontrados = del_inventario.get(clave, []) if clave else []
            if clave and en_el_catalogo[clave] > 1:
                motivo = (
                    "el nombre está repetido en el catálogo recibido"
                    if en_el_archivo[clave] > 1
                    else "otra fila del catálogo tiene el mismo nombre"
                )
            elif len(encontrados) == 1 and encontrados[0] not in usados:
                quedan[codigo] = (nombre, precio, encontrados[0])
                usados.add(encontrados[0])
                vinculados.append(codigo)
                continue
            elif len(encontrados) == 1:
                motivo = "otra fila del catálogo ya está vinculada a ese producto"
            elif encontrados:
                motivo = "más de un producto activo con ese nombre"
            else:
                motivo = "ningún producto activo con ese nombre"
            observaciones.append(f'{codigo} "{nombre}": sin código del sistema, {motivo}.')

        return {
            "total": len(recibidas),
            "nuevos": sorted(nuevos),
            "cambiados": sorted(cambiados),
            "sin_cambios": catalogo is not None
            and not nuevos
            and not vinculados
            and all(quedan[codigo][:2] == actuales[codigo][:2] for codigo in actuales),
            "observaciones": observaciones,
            "filas": quedan,
        }

    def cargar_catalogo(self, archivo, responsable=None, columnas=None):
        """
        Lee el catálogo del archivo y lo deja como el catálogo del proveedor,
        según resumen_catalogo: actualiza el precio de las filas que ya estaban
        (por el código del proveedor; el nombre se conserva), agrega las nuevas, conserva
        las que no vienen y guarda el código del sistema de las que se
        vincularon. Guarda el archivo, con su nombre original, su huella y la
        fecha y hora, como el más reciente, y anuncia la actualización. Si
        quedan filas sin cargar o sin código del sistema, avisa al gerente, en
        cada carga (también sin cambios). El inventario no cambia.

        Si el archivo se rechaza, no cambia nada. Si no trae ningún cambio, no
        se guarda ni se anuncia. Devuelve el resumen (resumen_catalogo).

        `columnas` son las que eligió el usuario en la carga manual, cuando no
        se reconocían por su título (leer_catalogo).
        """
        # Se importa acá: las tareas del módulo usan sus modelos.
        from .tasks import avisar_observaciones_del_catalogo

        filas = leer_catalogo(archivo, columnas=columnas)
        archivo.seek(0)
        contenido = archivo.read()
        nombre_archivo = os.path.basename(archivo.name)
        with transaction.atomic():
            resumen = self.resumen_catalogo(filas)
            if not resumen["sin_cambios"]:
                antes = filas_del_catalogo(self)
                catalogo, _ = CatalogoPrecios.objects.get_or_create(proveedor=self)
                guardados = {item.cod_prod_prov: item for item in catalogo.items.all()}
                actualizados, nuevos = [], []
                for codigo, (nombre, precio, cod_producto) in resumen["filas"].items():
                    item = guardados.get(codigo)
                    if item is None:
                        nuevos.append(
                            ItemCatalogoPrecios(
                                catalogo=catalogo,
                                cod_prod_prov=codigo,
                                cod_producto=cod_producto,
                                nombre_producto=nombre,
                                precio_compra=precio,
                            )
                        )
                    elif (item.nombre_producto, item.precio_compra, item.cod_producto) != (
                        nombre,
                        precio,
                        cod_producto,
                    ):
                        item.nombre_producto, item.precio_compra = nombre, precio
                        item.cod_producto = cod_producto
                        actualizados.append(item)
                ItemCatalogoPrecios.objects.bulk_update(
                    actualizados, ["nombre_producto", "precio_compra", "cod_producto"]
                )
                ItemCatalogoPrecios.objects.bulk_create(nuevos)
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
                # Del sistema si llegó por correo (sin responsable).
                registrar_log(
                    "Actualización de catálogo",
                    responsable,
                    *del_catalogo(self, antes, filas_del_catalogo(self), nombre_archivo[:100]),
                )
        if not resumen["sin_cambios"]:
            operacion_realizada.send_robust(
                sender=None,
                usuario=responsable,
                operacion="Actualización de catálogo",
                detalle=f"{self.nombre_proveedor}: {detalle_de_la_actualizacion(resumen)}",
                exito=True,
                error=None,
            )
        if resumen["observaciones"]:
            avisar_observaciones_del_catalogo(
                self.nombre_proveedor, nombre_archivo, resumen["observaciones"], responsable
            )
        return resumen

    def consultas_pendientes(self):
        """
        Las consultas de disponibilidad pendientes en las que participa el
        proveedor, aunque ya haya respondido, ordenadas por código. Una
        respondida también cuenta: todavía puede terminar en un pedido.
        """
        return Consulta.objects.filter(
            respuestas__proveedor=self,
            estado__in=[Consulta.Estado.PENDIENTE, Consulta.Estado.RESPONDIDA],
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
            pendientes = [pedido.cod_pedido for pedido in pedidos_pendientes_del_proveedor(self)]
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
    1 con el precio cambiado (TOR001)", sin las partes que no pasaron.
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
        # Cerrada con al menos una oferta: espera que el usuario la finalice.
        RESPONDIDA = "Respondida", "Respondida"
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
                condition=Q(estado__in=["Pendiente", "Respondida", "Finalizada", "Errónea"]),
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
            registrar_log("Consulta de disponibilidad", usuario, None, de_la_consulta(consulta))
            # robust: si no se puede pedir la tarea (el intermediario no
            # responde), la consulta queda registrada y el error, en el log.
            transaction.on_commit(
                lambda: enviar_correos_de_consulta.delay(consulta.pk), robust=True
            )
        return consulta

    @classmethod
    def consulta_automatica(cls, producto):
        """
        Inicia la reposición del producto empaquetado que quedó por debajo de su
        umbral: registra la consulta automática (sin usuario ni mensaje) a los
        proveedores activos que lo tienen vinculado en su catálogo, con su
        cantidad de reposición, y la anuncia a todos. Al terminar de guardarla,
        pide la tarea que les manda los correos, como la manual.

        No se inicia si el producto está en un pedido pendiente o en una
        consulta automática pendiente o respondida. Si ningún proveedor lo tiene
        en su catálogo, no registra nada y lo anuncia como falla.

        Con el producto bloqueado y releído: dos reposiciones del mismo producto
        al mismo tiempo registran una sola consulta (la segunda la encuentra).
        Devuelve la consulta, o None si no se registró.
        """
        from apps.inventario.models import ProductoEmpaquetado
        from apps.ventas.models import siguiente_codigo

        from .tasks import enviar_correos_de_consulta

        with transaction.atomic():
            vigente = ProductoEmpaquetado.objects.select_for_update().get(pk=producto.pk)
            en_curso = cls.objects.filter(
                es_automatica=True,
                estado__in=[cls.Estado.PENDIENTE, cls.Estado.RESPONDIDA],
                respuestas__items__producto=vigente,
            ).exists()
            if en_curso or producto_en_pedido_pendiente(vigente):
                return None

            proveedores = list(
                Proveedor.objects.filter(
                    baja=False, catalogo__items__cod_producto=vigente.cod_producto
                )
                .distinct()
                .order_by("nombre_proveedor", "pk")
            )
            consulta = None
            if proveedores:
                ahora = timezone.now()
                consulta = cls(
                    cod_consulta=siguiente_codigo(cls, "CON"),
                    usuario=None,
                    es_automatica=True,
                    fecha_hora_creacion=ahora,
                    fecha_hora_expiracion=ahora + PLAZO_DE_LA_CONSULTA,
                    mensaje="",
                    estado=cls.Estado.PENDIENTE,
                )
                consulta.full_clean()
                consulta.save()
                for proveedor in proveedores:
                    respuesta = RespuestaProveedor(
                        proveedor=proveedor,
                        consulta=consulta,
                        estado=RespuestaProveedor.Estado.PENDIENTE,
                        codigo_enlace=hashlib.sha256(
                            secrets.token_urlsafe(32).encode()
                        ).hexdigest(),
                        enviado=False,
                    )
                    respuesta.full_clean()
                    respuesta.save()
                    item = ItemConsulta(
                        respuesta=respuesta,
                        producto=vigente,
                        cant_solicitada=vigente.cant_reposicion,
                    )
                    item.full_clean()
                    item.save()
                registrar_log("Reposición automática", None, None, de_la_consulta(consulta))
                # robust: si no se puede pedir la tarea, la consulta queda
                # registrada y el error, en el log.
                transaction.on_commit(
                    lambda: enviar_correos_de_consulta.delay(consulta.pk), robust=True
                )

        producto_y_codigo = f"{vigente.nombre} ({vigente.cod_producto})"
        if consulta is None:
            detalle = (
                f"No se pudo iniciar la reposición de {producto_y_codigo}: ningún proveedor lo "
                "tiene en su catálogo."
            )
        else:
            cantidad = vigente.cant_reposicion
            detalle = (
                f"{consulta.cod_consulta}: {producto_y_codigo}, {cantidad} "
                f"{'unidad' if cantidad == 1 else 'unidades'}"
            )
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Reposición automática",
            detalle=detalle,
            exito=consulta is not None,
            error=None,
        )
        return consulta

    def analisis(self):
        """
        El análisis de las respuestas: las ofertas (las respuestas con al menos
        un producto disponible), de la mejor a la peor: primero las que tienen
        más productos disponibles, después las de menor precio total y, si
        empatan, por el nombre del proveedor. Aparte, por nombre, los que
        respondieron sin nada disponible (sin oferta), los que no respondieron
        (les llegó el correo) y aquellos a los que no se les pudo enviar.

        Devuelve un diccionario: "ofertas" (cada una con el proveedor, la
        respuesta, sus productos, cuántos están disponibles, de cuántos
        —"cantidad_productos"— y el precio total), "sin_oferta",
        "no_respondieron", "no_enviados" (los proveedores), y "respondieron" de
        "consultados" (los que recibieron el correo).
        """
        ofertas, sin_oferta, no_respondieron, no_enviados = [], [], [], []
        respuestas = self.respuestas.select_related("proveedor").prefetch_related("items__producto")
        for respuesta in respuestas:
            if not respuesta.enviado:
                no_enviados.append(respuesta.proveedor)
            elif respuesta.estado == RespuestaProveedor.Estado.PENDIENTE:
                no_respondieron.append(respuesta.proveedor)
            else:
                productos = sorted(respuesta.items.all(), key=lambda item: item.pk)
                disponibles = sum(1 for item in productos if item.hay_disponible)
                if disponibles:
                    ofertas.append(
                        {
                            "proveedor": respuesta.proveedor,
                            "respuesta": respuesta,
                            "productos": productos,
                            "disponibles": disponibles,
                            "cantidad_productos": len(productos),
                            "total": respuesta.precio_total_consulta,
                        }
                    )
                else:
                    sin_oferta.append(respuesta.proveedor)

        def por_nombre(proveedor):
            return proveedor.nombre_proveedor.lower()

        ofertas.sort(
            key=lambda oferta: (
                -oferta["disponibles"],
                oferta["total"],
                por_nombre(oferta["proveedor"]),
            )
        )
        respondieron = len(ofertas) + len(sin_oferta)
        return {
            "ofertas": ofertas,
            "sin_oferta": sorted(sin_oferta, key=por_nombre),
            "no_respondieron": sorted(no_respondieron, key=por_nombre),
            "no_enviados": sorted(no_enviados, key=por_nombre),
            "respondieron": respondieron,
            "consultados": respondieron + len(no_respondieron),
        }

    def cerrar(self, ahora=None):
        """
        Cierra la consulta pendiente si ya respondieron todos los proveedores a
        los que les llegó el correo o si pasó su vencimiento (a la hora justa
        todavía no): queda respondida si hay al menos una oferta, o finalizada
        si no hay ninguna. Lo avisa y, al terminar de guardar, pide el correo
        para quien la hizo. Una automática con ofertas pide además el pedido a
        la mejor (en segundo plano); sin ofertas, avisa a todos que la
        reposición no se concretó. Devuelve si la cerró.

        Con la consulta bloqueada y releída: dos cierres al mismo tiempo la
        cierran una sola vez (el segundo la encuentra cerrada).
        """
        # Se importan acá: las tareas usan los modelos.
        from apps.pedidos.tasks import realizar_pedido_automatico

        from .tasks import enviar_correo_de_respuestas

        ahora = ahora or timezone.now()
        with transaction.atomic():
            consulta = Consulta.objects.select_for_update().get(pk=self.pk)
            if consulta.estado != Consulta.Estado.PENDIENTE:
                return False
            faltan = consulta.respuestas.filter(
                enviado=True, estado=RespuestaProveedor.Estado.PENDIENTE
            ).exists()
            if faltan and ahora <= consulta.fecha_hora_expiracion:
                return False
            analisis = consulta.analisis()
            anterior = de_la_consulta(consulta)
            consulta.estado = (
                Consulta.Estado.RESPONDIDA if analisis["ofertas"] else Consulta.Estado.FINALIZADA
            )
            consulta.save(update_fields=["estado"])
            registrar_log("Cierre de consulta", None, anterior, de_la_consulta(consulta))
            # robust: si no se puede pedir el correo, la consulta queda cerrada y
            # el error, en el log.
            transaction.on_commit(
                lambda: enviar_correo_de_respuestas.delay(consulta.pk), robust=True
            )
            # Una automática con ofertas termina sola en el pedido a la mejor.
            if consulta.es_automatica and analisis["ofertas"]:
                transaction.on_commit(
                    lambda: realizar_pedido_automatico.delay(consulta.pk), robust=True
                )
        self.refresh_from_db()
        if analisis["ofertas"]:
            detalle = (
                f"{self.cod_consulta}: respondieron {analisis['respondieron']} de "
                f"{analisis['consultados']} proveedores"
            )
        else:
            detalle = f"{self.cod_consulta}: ningún proveedor tiene los productos disponibles"
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Respuestas de consulta listas",
            detalle=detalle,
            exito=True,
            error=None,
        )
        if self.es_automatica and not analisis["ofertas"]:
            # La reposición no se concretó: hay que reponer el producto por otro
            # lado. Todos los proveedores recibieron los mismos productos.
            primera = self.respuestas.order_by("pk").first()
            productos = ", ".join(
                f"{item.producto.nombre} ({item.producto.cod_producto})"
                for item in primera.items.select_related("producto").order_by("pk")
            )
            operacion_realizada.send_robust(
                sender=None,
                usuario=None,
                operacion="Reposición automática",
                detalle=(
                    f"La reposición automática de {productos} no se concretó: ningún proveedor lo "
                    "tiene disponible. Realice otro pedido."
                ),
                exito=False,
                error=None,
            )
        return True

    @classmethod
    def cerrar_vencidas(cls, ahora=None):
        """
        Cierra las consultas pendientes que pasaron su vencimiento (las 48
        horas), aunque falten respuestas. La usan la tarea de cada hora y las
        pantallas de las consultas al abrirse.
        """
        ahora = ahora or timezone.now()
        vencidas = cls.objects.filter(
            estado=cls.Estado.PENDIENTE, fecha_hora_expiracion__lt=ahora
        ).order_by("pk")
        for consulta in vencidas:
            consulta.cerrar_o_avisar(ahora)

    def cerrar_o_avisar(self, ahora=None):
        """
        Cierra la consulta (cerrar). Si falla, queda pendiente (la cierra la
        próxima revisión), la falla queda en el registro del servidor y se
        anuncia como no realizada.
        """
        try:
            self.cerrar(ahora)
        except Exception as falla:
            registro.exception("No se pudo cerrar la consulta %s.", self.cod_consulta)
            operacion_realizada.send_robust(
                sender=None,
                usuario=None,
                operacion="Cierre de consulta",
                detalle=self.cod_consulta,
                exito=False,
                error=str(falla),
            )

    def finalizar(self, usuario):
        """
        Finaliza la consulta respondida, sin hacer ningún pedido, y lo anuncia.
        Con la consulta bloqueada y releída; si ya no está respondida (por
        ejemplo, otro usuario la finalizó), lo informa.
        """
        with transaction.atomic():
            consulta = Consulta.objects.select_for_update().get(pk=self.pk)
            if consulta.estado != Consulta.Estado.RESPONDIDA:
                raise ValidationError("La consulta ya no se puede finalizar: no está respondida.")
            anterior = de_la_consulta(consulta)
            consulta.estado = Consulta.Estado.FINALIZADA
            consulta.save(update_fields=["estado"])
            registrar_log("Consulta finalizada", usuario, anterior, de_la_consulta(consulta))
        self.refresh_from_db()
        operacion_realizada.send_robust(
            sender=None,
            usuario=usuario,
            operacion="Consulta finalizada",
            detalle=self.cod_consulta,
            exito=True,
            error=None,
        )


def error_del_precio(precio, cantidad):
    """
    Controla el precio unitario de un producto disponible de la respuesta y el
    total que da con la cantidad solicitada. Devuelve el mensaje del primer
    problema, o None si está bien. La usan la respuesta y su formulario, para
    que los dos informen lo mismo.
    """
    if precio is None:
        return "El precio unitario es obligatorio."
    if not precio.is_finite():
        return "El precio unitario debe ser un número."
    if precio <= 0:
        return "El precio debe ser mayor a 0."
    # Se mira el exponente y no se hacen cuentas: un número enorme no las
    # soporta.
    if precio.normalize().as_tuple().exponent < -2:
        return "El precio admite hasta dos decimales."
    if precio > Decimal("99999999.99"):
        return "El precio no puede superar 99.999.999,99."
    if precio * cantidad > Decimal("99999999.99"):
        return "El precio total no puede superar 99.999.999,99."
    return None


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

    @classmethod
    def abrir(cls, codigo, ahora=None, bloquear=False):
        """
        Busca la respuesta por el código de su enlace y controla que se pueda
        usar. Devuelve la respuesta, sin cambiar nada.

        Si no se puede usar, lanza el error con el mensaje para el proveedor, en
        este orden: un código que no existe, el de un correo que no salió o el
        de un proveedor dado de baja no son válidos (el mismo mensaje, para no
        dar información a quien pruebe códigos); después, si ya se respondió; y
        si pasaron más de 48 horas desde la consulta (a la hora justa del
        vencimiento todavía vale) o la consulta ya no está pendiente.

        Con bloquear, dentro de una transacción, bloquea la respuesta y la lee
        después de bloquearla: dos respuestas con el mismo enlace se hacen de a
        una, y la segunda lo encuentra usado.
        """
        ahora = ahora or timezone.now()
        # Solo se bloquea la respuesta, no su consulta ni su proveedor: así las
        # respuestas de los otros proveedores de la consulta no esperan.
        respuestas = cls.objects.select_for_update(of=("self",)) if bloquear else cls.objects
        respuesta = (
            respuestas.select_related("proveedor", "consulta")
            .filter(codigo_enlace=hashlib.sha256(codigo.encode()).hexdigest())
            .first()
        )
        if respuesta is None or not respuesta.enviado or respuesta.proveedor.baja:
            raise ValidationError("El enlace no es válido.", code="enlace")
        if respuesta.estado == cls.Estado.RESPONDIDA:
            raise ValidationError(
                "El enlace ya fue utilizado para responder la consulta.", code="enlace"
            )
        consulta = respuesta.consulta
        if ahora > consulta.fecha_hora_expiracion or consulta.estado != Consulta.Estado.PENDIENTE:
            raise ValidationError(
                "El enlace venció: pasaron más de 48 horas desde la consulta.", code="enlace"
            )
        return respuesta

    @classmethod
    def responder(cls, codigo, items):
        """
        Registra la respuesta del enlace. items tiene, por código de producto
        de la consulta, la disponibilidad y el precio unitario:
        {"MAR001": (True, Decimal("1500.00")), "CLV001": (False, None)}. El
        precio total de cada producto lo calcula el sistema (precio unitario
        por cantidad solicitada); el precio de un producto no disponible se
        ignora, y los códigos que no son de la consulta también.

        Todo en una transacción, con la respuesta bloqueada y releída (abrir):
        si el enlace ya no se puede usar, o algún dato no se acepta, no guarda
        nada y lanza el error (los de cada producto, en su código; el de la
        suma, general). Si todo está bien, guarda cada producto y la respuesta:
        respondida, con la fecha y hora y la suma de los disponibles (vacía si
        no tiene ninguno: sin oferta). La consulta sigue pendiente. Devuelve la
        respuesta.
        """
        with transaction.atomic():
            respuesta = cls.abrir(codigo, bloquear=True)
            anterior = de_la_respuesta(respuesta)
            productos = list(respuesta.items.select_related("producto").order_by("pk"))

            errores = {}
            for item in productos:
                codigo_producto = item.producto.cod_producto
                hay_disponible, precio = items.get(codigo_producto, (None, None))
                if hay_disponible is None:
                    errores[codigo_producto] = ["Indicá si tenés disponible el producto."]
                    continue
                item.hay_disponible = bool(hay_disponible)
                item.precio_unit = item.precio_total = None
                if item.hay_disponible:
                    error = error_del_precio(precio, item.cant_solicitada)
                    if error:
                        errores[codigo_producto] = [error]
                        continue
                    item.precio_unit = precio
                    item.precio_total = precio * item.cant_solicitada
            if errores:
                raise ValidationError(errores)

            disponibles = [item.precio_total for item in productos if item.hay_disponible]
            suma = sum(disponibles) if disponibles else None
            if suma is not None and suma > Decimal("99999999.99"):
                raise ValidationError(
                    {"__all__": ["El total de la respuesta no puede superar 99.999.999,99."]}
                )

            for item in productos:
                item.full_clean()
                item.save()
            respuesta.precio_total_consulta = suma
            respuesta.estado = cls.Estado.RESPONDIDA
            respuesta.fecha_hora_respuesta = timezone.now()
            respuesta.full_clean()
            respuesta.save()
            registrar_log("Respuesta de consulta", None, anterior, de_la_respuesta(respuesta))
        # Si era la última que faltaba, la consulta se cierra; si el cierre
        # falla, la respuesta ya quedó registrada.
        respuesta.consulta.cerrar_o_avisar()
        return respuesta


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

    def revisar_cambios(self, cambios, mostrados):
        """
        Controla los cambios a mano de las filas del catálogo, sin guardar nada.
        `cambios` tiene, por código del proveedor, el código del sistema, el
        nombre y el precio nuevos; `mostrados`, con la misma forma, lo que
        mostraba la pantalla. Devuelve los cambios como se guardarían (el código
        sin los espacios de los extremos y en mayúsculas, el nombre sin los
        espacios de los extremos), solo de las filas que cambian.

        Si no se puede, lanza el error, en este orden: el proveedor dado de
        baja; una fila que no es del catálogo o que ya no es como se mostró (el
        catálogo cambió mientras se editaba); ningún cambio; y los datos de cada
        fila, por código del proveedor. El código del sistema puede quedar vacío
        o ser el de un producto empaquetado activo, y no puede quedar repetido en
        el catálogo (dos filas pueden intercambiar los suyos).
        """
        from apps.inventario.models import ProductoEmpaquetado

        if Proveedor.objects.get(pk=self.proveedor_id).baja:
            raise ValidationError("El proveedor ya está dado de baja.")
        filas = {item.cod_prod_prov: item for item in self.items.all()}

        def actual(codigo):
            item = filas[codigo]
            return (item.cod_producto, item.nombre_producto, item.precio_compra)

        if (
            set(cambios) != set(mostrados)
            or any(codigo not in filas for codigo in cambios)
            or any(tuple(mostrados[codigo]) != actual(codigo) for codigo in cambios)
        ):
            raise ValidationError(
                "El catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar.",
                code="cambio",
            )

        nuevos = {
            codigo: ((cod_producto or "").strip().upper(), (nombre or "").strip(), precio)
            for codigo, (cod_producto, nombre, precio) in cambios.items()
        }
        nuevos = {codigo: datos for codigo, datos in nuevos.items() if datos != actual(codigo)}
        if not nuevos:
            raise ValidationError("No se modificó ninguna fila.")

        activos = set(
            ProductoEmpaquetado.objects.filter(
                baja=False, cod_producto__in=[datos[0] for datos in nuevos.values() if datos[0]]
            ).values_list("cod_producto", flat=True)
        )
        # Los códigos del sistema como quedarían, para no repetir ninguno.
        quedarian = Counter(
            nuevos[codigo][0] if codigo in nuevos else item.cod_producto
            for codigo, item in filas.items()
        )
        errores = {}
        for codigo, (cod_producto, nombre, precio) in nuevos.items():
            if cod_producto and cod_producto not in activos:
                errores[codigo] = ["El código no existe en el inventario."]
            elif cod_producto and quedarian[cod_producto] > 1:
                errores[codigo] = ["Otra fila del catálogo ya tiene ese código."]
            elif not nombre:
                errores[codigo] = ["El nombre es obligatorio."]
            elif len(nombre) > 300:
                errores[codigo] = ["El nombre no puede superar los 300 caracteres."]
            elif precio is None:
                errores[codigo] = ["Ingrese el precio de compra."]
            elif not precio.is_finite():
                errores[codigo] = ["El precio de compra debe ser un número."]
            elif precio < 0:
                errores[codigo] = ["El precio de compra no puede ser negativo."]
            elif precio.normalize().as_tuple().exponent < -2:
                errores[codigo] = ["El precio de compra admite hasta dos decimales."]
            elif precio > Decimal("99999999.99"):
                errores[codigo] = ["El precio de compra no puede superar 99.999.999,99."]
        if errores:
            raise ValidationError(errores)
        return nuevos

    def modificar_filas(self, cambios, mostrados, responsable=None):
        """
        Modifica a mano el código del sistema, el nombre y el precio de las
        filas del catálogo (revisar_cambios) y lo anuncia. El código del
        proveedor no cambia, y el archivo del catálogo tampoco: el que se
        descarga sigue siendo el original.

        Todo en una transacción, con el catálogo bloqueado y releído: dos
        modificaciones del mismo catálogo se hacen de a una, y la segunda ve el
        cambio de la primera (el catálogo cambió). Con un error, no guarda nada.
        `responsable` es quien la hace, para el anuncio.
        """
        with transaction.atomic():
            list(CatalogoPrecios.objects.select_for_update().filter(pk=self.pk))
            nuevos = self.revisar_cambios(cambios, mostrados)
            antes = filas_del_catalogo(self.proveedor)
            filas = {
                item.cod_prod_prov: item for item in self.items.filter(cod_prod_prov__in=nuevos)
            }
            # Primero se vacían los códigos que cambian: así dos filas pueden
            # intercambiar los suyos sin que la base los vea repetidos.
            for codigo, (cod_producto, _, _) in nuevos.items():
                if filas[codigo].cod_producto != cod_producto:
                    filas[codigo].cod_producto = ""
                    filas[codigo].save(update_fields=["cod_producto"])
            for codigo, (cod_producto, nombre, precio) in nuevos.items():
                item = filas[codigo]
                item.cod_producto, item.nombre_producto, item.precio_compra = (
                    cod_producto,
                    nombre,
                    precio,
                )
                item.full_clean()
                item.save()
            registrar_log(
                "Modificación manual de catálogo",
                responsable,
                *del_catalogo(self.proveedor, antes, filas_del_catalogo(self.proveedor)),
            )
        operacion_realizada.send_robust(
            sender=None,
            usuario=responsable,
            operacion="Modificación manual de catálogo",
            detalle=detalle_de_la_edicion(self.proveedor.nombre_proveedor, nuevos),
            exito=True,
            error=None,
        )
        return nuevos


def detalle_de_la_edicion(nombre_proveedor, filas):
    """El detalle del anuncio: "Distribuidora Pérez S.R.L.: 2 filas (LT-01, LT-04)"."""
    cantidad = len(filas)
    return (
        f"{nombre_proveedor}: {cantidad} fila{'s' if cantidad != 1 else ''} "
        f"({', '.join(sorted(filas))})"
    )


class ItemCatalogoPrecios(models.Model):
    """
    Un producto del catálogo de un proveedor, con su precio de compra. El
    proveedor lo identifica con su propio código (cod_prod_prov); el código del
    sistema (cod_producto) es el del producto activo del inventario que tiene el
    mismo nombre, o queda vacío si no hay uno solo.
    """

    catalogo = models.ForeignKey(
        CatalogoPrecios,
        on_delete=models.PROTECT,
        related_name="items",
        verbose_name="catálogo",
    )
    # El código del producto en el inventario, si se encontró: letras mayúsculas y números.
    cod_producto = models.CharField(
        "código del producto", max_length=20, blank=True, validators=[validar_codigo]
    )
    # El código con el que el proveedor identifica el producto, tal como lo usa él.
    cod_prod_prov = models.CharField("código del producto del proveedor", max_length=50)
    # Obligatorio: con el nombre se vincula la fila al inventario.
    nombre_producto = models.CharField(
        "nombre del producto",
        max_length=300,
        error_messages={
            "blank": "El nombre es obligatorio.",
            "max_length": "El nombre no puede superar los 300 caracteres.",
        },
    )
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
                fields=["catalogo", "cod_prod_prov"], name="item_catalogo_codigo_proveedor_unico"
            ),
            # Dos filas no se vinculan al mismo producto; las vacías pueden ser varias.
            models.UniqueConstraint(
                fields=["catalogo", "cod_producto"],
                condition=~Q(cod_producto=""),
                name="item_catalogo_codigo_unico",
            ),
            models.CheckConstraint(
                condition=Q(precio_compra__gte=0),
                name="item_catalogo_precio_no_negativo",
            ),
            models.CheckConstraint(
                condition=~Q(nombre_producto=""),
                name="item_catalogo_nombre_obligatorio",
            ),
        ]

    def __str__(self):
        return f"{self.cod_prod_prov} — {self.nombre_producto}"

    @classmethod
    def datos_para_pedido(cls):
        """
        Las filas de los catálogos que se pueden pedir: de un proveedor activo,
        vinculadas a un producto empaquetado activo y con precio mayor a 0.
        """
        from apps.inventario.models import ProductoEmpaquetado

        return cls.objects.filter(
            catalogo__proveedor__baja=False,
            precio_compra__gt=0,
            cod_producto__in=ProductoEmpaquetado.objects.filter(baja=False).values("cod_producto"),
        )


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
