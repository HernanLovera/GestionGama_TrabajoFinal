"""
Modelos del módulo de Usuarios — Gestión Gama.

El usuario del sistema, con sus datos, su estado, su contraseña cifrada y sus
roles, y sus operaciones: la confirmación o el rechazo del registro, la
modificación de sus datos y de sus roles, y la baja, que es lógica.

El registro de una cuenta, mientras el solicitante no confirma su correo: al
confirmarlo, da de alta la cuenta pendiente, con el rol Empleado.
"""

import logging
import re
from datetime import timedelta

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import PermissionsMixin
from django.contrib.auth.password_validation import (
    CommonPasswordValidator,
    NumericPasswordValidator,
    UserAttributeSimilarityValidator,
)
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator, RegexValidator
from django.db import IntegrityError, models, transaction
from django.db.models import Q
from django.utils import timezone

from .managers import UsuarioManager

# Las fallas que no se muestran al usuario quedan en el registro del servidor.
fallas = logging.getLogger(__name__)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """
    Usuario del sistema. Inicia sesión con su correo. El DNI y el correo no se
    repiten, aunque la cuenta esté pendiente o dada de baja.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        ACTIVO = "Activo", "Activo"
        INACTIVO = "Inactivo", "Inactivo"

    class Tema(models.TextChoices):
        """Tema visual de la interfaz, que persiste entre las sesiones del usuario."""

        CLARO = "claro", "Claro"
        OSCURO = "oscuro", "Oscuro"

    nombre_usuario = models.CharField(
        "nombre",
        max_length=50,
        validators=[RegexValidator(r"\A[A-Za-zÁÉÍÓÚáéíóúÜüÑñ ]+\Z")],
        error_messages={
            "blank": "El nombre es obligatorio.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
            "invalid": "El nombre solo puede tener letras y espacios.",
        },
    )
    apellido_usuario = models.CharField(
        "apellido",
        max_length=50,
        validators=[RegexValidator(r"\A[A-Za-zÁÉÍÓÚáéíóúÜüÑñ ]+\Z")],
        error_messages={
            "blank": "El apellido es obligatorio.",
            "max_length": "El apellido no puede superar los 50 caracteres.",
            "invalid": "El apellido solo puede tener letras y espacios.",
        },
    )
    # Solo los dígitos del 0 al 9, sin empezar con 0: así cada persona tiene una
    # sola forma de escribir su DNI.
    dni_usuario = models.CharField(
        "DNI",
        max_length=15,
        unique=True,
        validators=[RegexValidator(r"\A[1-9][0-9]{6,7}\Z")],
        error_messages={
            "blank": "El DNI es obligatorio.",
            "invalid": "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios.",
            "unique": "Ya existe una cuenta con ese DNI.",
        },
    )
    # El dominio tiene que tener su extensión: no se admite "localhost" ni una
    # dirección IP entre corchetes. Distingue mayúsculas.
    correo_usuario = models.CharField(
        "correo electrónico",
        max_length=80,
        unique=True,
        validators=[EmailValidator(allowlist=[]), RegexValidator(r"@\[", inverse_match=True)],
        error_messages={
            "blank": "El correo es obligatorio.",
            "max_length": "El correo no puede superar los 80 caracteres.",
            "invalid": "El correo debe tener el formato nombre@dominio.extensión.",
            "unique": "Ya existe una cuenta con ese correo.",
        },
    )
    telefono_usuario = models.CharField(
        "teléfono",
        max_length=20,
        validators=[RegexValidator(r"\A[0-9]{10,15}\Z")],
        error_messages={
            "blank": "El teléfono es obligatorio.",
            "invalid": "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
        },
    )
    direccion_usuario = models.CharField(
        "dirección",
        max_length=100,
        error_messages={
            "blank": "La dirección es obligatoria.",
            "max_length": "La dirección no puede superar los 100 caracteres.",
        },
    )
    # La contraseña se guarda cifrada: no se puede recuperar.
    password = models.CharField("contraseña", max_length=128, db_column="contrasena_usuario")
    estado = models.CharField(
        "estado", max_length=10, choices=Estado.choices, default=Estado.PENDIENTE
    )
    baja = models.BooleanField("dado de baja", default=False)
    # El identificador fijo de la cuenta de Google con la que se registró: no
    # cambia aunque la persona cambie su correo en Google. Las cuentas con
    # contraseña no lo tienen.
    id_google_usuario = models.CharField(
        "cuenta de Google", max_length=255, null=True, blank=True, unique=True
    )
    roles = models.ManyToManyField(
        "roles.Rol", related_name="usuarios", blank=True, verbose_name="roles"
    )
    tema = models.CharField(
        "tema de la interfaz", max_length=10, choices=Tema.choices, default=Tema.CLARO
    )
    # Solo para entrar al admin.
    is_staff = models.BooleanField("acceso al admin", default=False)

    USERNAME_FIELD = "correo_usuario"
    EMAIL_FIELD = "correo_usuario"
    REQUIRED_FIELDS = [
        "nombre_usuario",
        "apellido_usuario",
        "dni_usuario",
        "telefono_usuario",
        "direccion_usuario",
    ]

    objects = UsuarioManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        constraints = [
            # Dado de baja si y solo si está Inactivo.
            models.CheckConstraint(
                condition=Q(baja=True, estado="Inactivo")
                | Q(baja=False, estado__in=["Pendiente", "Activo"]),
                name="usuario_estado_coherente_con_la_baja",
            ),
        ]

    def __str__(self):
        return f"{self.nombre_usuario} {self.apellido_usuario}"

    @property
    def is_active(self):
        """Solo un usuario activo (confirmado y no dado de baja) puede iniciar sesión."""
        return self.estado == self.Estado.ACTIVO and not self.baja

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
            for campo in ("dni_usuario", "telefono_usuario"):
                lista = errores.get(campo, [])
                if any(e.code != "max_length" for e in lista):
                    errores[campo] = [e for e in lista if e.code != "max_length"]
            raise ValidationError(errores)

    @classmethod
    def validar_registro(cls, nombre, apellido, dni, correo, telefono, direccion, contrasena):
        """
        Controla los datos de un registro sin guardar nada. Si algún dato es
        inválido, informa todos los errores juntos, cada uno en su dato (los de
        la contraseña, en password). Si están bien, devuelve la cuenta armada,
        todavía sin guardar, con los datos sin los espacios de los extremos.
        """
        usuario = cls(
            nombre_usuario=nombre.strip(),
            apellido_usuario=apellido.strip(),
            dni_usuario=dni.strip(),
            correo_usuario=correo.strip(),
            telefono_usuario=telefono.strip(),
            direccion_usuario=direccion.strip(),
            estado=cls.Estado.PENDIENTE,
        )
        errores = {}
        try:
            usuario.full_clean(exclude=["password"])
        except ValidationError as error:
            errores = error.message_dict
        # La contraseña: los requisitos del registro y los controles de Django
        # (comunes, parecidas a los datos del usuario, solo números).
        if not contrasena:
            errores["password"] = ["La contraseña es obligatoria."]
        else:
            faltan = []
            if len(contrasena) < 8:
                faltan.append("La contraseña debe tener al menos 8 caracteres.")
            if not any(letra.isupper() for letra in contrasena):
                faltan.append("La contraseña debe tener al menos una letra mayúscula.")
            if not re.search(r"[0-9]", contrasena):
                faltan.append("La contraseña debe tener al menos un número.")
            if not any(not c.isalnum() and not c.isspace() for c in contrasena):
                faltan.append("La contraseña debe tener al menos un carácter especial.")
            controles = (
                (
                    UserAttributeSimilarityValidator(
                        user_attributes=(
                            "nombre_usuario",
                            "apellido_usuario",
                            "dni_usuario",
                            "correo_usuario",
                        )
                    ),
                    "La contraseña se parece demasiado a los datos del usuario.",
                ),
                (CommonPasswordValidator(), "La contraseña es demasiado común."),
                (NumericPasswordValidator(), "La contraseña no puede tener solo números."),
            )
            for control, mensaje in controles:
                try:
                    control.validate(contrasena, usuario)
                except ValidationError:
                    faltan.append(mensaje)
            if faltan:
                errores["password"] = faltan
        if errores:
            raise ValidationError(errores)
        return usuario

    @classmethod
    def validar_registro_con_google(cls, nombre, apellido, correo, dni, telefono, direccion):
        """
        Controla los datos de un registro con Google sin guardar nada, con las
        reglas y los mensajes del usuario, sin la contraseña. El correo es el de
        Google: si ya tiene una cuenta, se indica cómo entrar. Un registro sin
        confirmar con el mismo DNI bloquea; con el mismo correo no, porque
        Google prueba que la persona es dueña de ese correo. Si están bien,
        devuelve la cuenta armada, todavía sin guardar.
        """
        usuario = cls(
            nombre_usuario=nombre.strip(),
            apellido_usuario=apellido.strip(),
            dni_usuario=dni.strip(),
            correo_usuario=correo.strip(),
            telefono_usuario=telefono.strip(),
            direccion_usuario=direccion.strip(),
            estado=cls.Estado.PENDIENTE,
        )
        errores = {}
        try:
            usuario.full_clean(exclude=["password", "id_google_usuario"])
        except ValidationError as error:
            for campo, lista in error.error_dict.items():
                errores[campo] = [
                    (
                        "Ya existe una cuenta con ese correo. Inicie sesión con su contraseña "
                        "y vincule Google desde Mi cuenta."
                        if campo == "correo_usuario" and e.code == "unique"
                        else e.messages[0]
                    )
                    for e in lista
                ]
        if "dni_usuario" not in errores:
            # Solo el DNI: con el correo vacío, el control de los registros sin
            # confirmar no encuentra ninguno con ese correo.
            try:
                Registro(dni_registro=usuario.dni_usuario, correo_registro="").clean()
            except ValidationError as error:
                errores["dni_usuario"] = error.message_dict["dni_registro"]
        if errores:
            raise ValidationError(errores)
        return usuario

    @classmethod
    def registrar_con_google(cls, id_google, nombre, apellido, correo, dni, telefono, direccion):
        """
        Da de alta la cuenta pendiente de un registro con Google, con el rol
        Empleado, vinculada a la cuenta de Google y sin contraseña propia, y la
        devuelve. Si había un registro sin confirmar con ese correo, lo vence.
        Si la cuenta de Google ya está registrada, o algún dato es inválido, lo
        informa y no da de alta nada.
        """
        from .auditoria import vencer_con_log

        ya_registrada = "Esa cuenta de Google ya está registrada. Inicie sesión con Google."
        if cls.objects.filter(id_google_usuario=id_google).exists():
            raise ValidationError(ya_registrada)
        usuario = cls.validar_registro_con_google(
            nombre, apellido, correo, dni, telefono, direccion
        )
        usuario.id_google_usuario = id_google
        usuario.set_unusable_password()
        rol = cls._meta.get_field("roles").related_model
        empleado = [r for r in rol.objects.filter(baja=False) if r.es_empleado]
        try:
            with transaction.atomic():
                usuario.save()
                usuario.roles.set(empleado)
                for registro in Registro.objects.select_for_update().filter(
                    estado=Registro.Estado.SIN_CONFIRMAR, correo_registro=usuario.correo_usuario
                ):
                    vencer_con_log(registro)
        except IntegrityError:
            # Otro registro se guardó mientras tanto: se vuelve a controlar,
            # para informar qué se repitió.
            if cls.objects.filter(id_google_usuario=id_google).exists():
                raise ValidationError(ya_registrada) from None
            cls.validar_registro_con_google(nombre, apellido, correo, dni, telefono, direccion)
            raise
        return usuario

    def validar_vincular_google(self, id_google, correo):
        """
        Controla, sin guardar nada, que se pueda vincular esta cuenta a la
        cuenta de Google: que no esté vinculada, que esa cuenta de Google no
        sea de otra cuenta y que su correo no sea el de otra cuenta del sistema
        (el correo de Google puede ser distinto del de esta cuenta).
        """
        if self.id_google_usuario:
            raise ValidationError("Su cuenta ya está vinculada a una cuenta de Google.")
        otras = type(self).objects.exclude(pk=self.pk)
        if otras.filter(id_google_usuario=id_google).exists():
            raise ValidationError("Esa cuenta de Google ya está vinculada a otra cuenta.")
        if otras.filter(correo_usuario=correo).exists():
            raise ValidationError(
                "El correo de esa cuenta de Google pertenece a otra cuenta del sistema."
            )

    def vincular_google(self, id_google, correo):
        """
        Vincula la cuenta de Google (su identificador fijo) a esta cuenta, que
        desde entonces entra también con Google. Los datos, el correo y la
        contraseña no cambian. Se hace con el usuario bloqueado y releído, y
        vuelve a controlar todo.
        """
        with transaction.atomic():
            list(type(self).objects.select_for_update().filter(pk=self.pk))
            self.refresh_from_db()
            self.validar_vincular_google(id_google, correo)
            self.id_google_usuario = id_google
            self.save(update_fields=["id_google_usuario"])
        return self

    def confirmar_registro(self):
        """Activa una cuenta pendiente."""
        with transaction.atomic():
            # Un rechazo simultáneo pudo haber borrado la solicitud.
            if not list(type(self).objects.select_for_update().filter(pk=self.pk)):
                raise ValidationError("La solicitud de registro ya no existe.")
            self.refresh_from_db()
            if self.estado != self.Estado.PENDIENTE:
                raise ValidationError("El registro no está pendiente de confirmación.")
            self.estado = self.Estado.ACTIVO
            self.save(update_fields=["estado"])
        return self

    def rechazar_registro(self):
        """Borra una cuenta pendiente: su DNI y su correo se pueden volver a usar."""
        with transaction.atomic():
            # Un rechazo simultáneo pudo haber borrado la solicitud.
            if not list(type(self).objects.select_for_update().filter(pk=self.pk)):
                raise ValidationError("La solicitud de registro ya no existe.")
            self.refresh_from_db()
            if self.estado != self.Estado.PENDIENTE:
                raise ValidationError("El registro no está pendiente de confirmación.")
            self.delete()

    def modificar(self, nombre, apellido, telefono, direccion):
        """
        Modifica el nombre, el apellido, el teléfono y la dirección, sin los
        espacios de los extremos, y devuelve el usuario. El DNI y el correo no
        se modifican. Solo un usuario activo; si algún dato es inválido, no
        cambia nada.
        """
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if not self.is_active:
                    raise ValidationError("No se puede modificar: el usuario no está activo.")
                self.nombre_usuario = nombre.strip()
                self.apellido_usuario = apellido.strip()
                self.telefono_usuario = telefono.strip()
                self.direccion_usuario = direccion.strip()
                self.full_clean(exclude=["password"])
                self.save(
                    update_fields=[
                        "nombre_usuario",
                        "apellido_usuario",
                        "telefono_usuario",
                        "direccion_usuario",
                    ]
                )
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def modificar_roles(self, roles):
        """
        Deja al usuario exactamente con esos roles. No se asigna el rol de
        gerente ni un rol dado de baja, y al usuario gerente no se le modifican
        los roles. Solo un usuario activo.
        """
        roles = list(roles)
        with transaction.atomic():
            list(type(self).objects.select_for_update().filter(pk=self.pk))
            self.refresh_from_db()
            if not self.is_active:
                raise ValidationError(
                    "No se pueden modificar los roles: el usuario no está activo."
                )
            if any(rol.es_gerente for rol in self.roles.all()):
                raise ValidationError("Los roles del usuario gerente no se pueden modificar.")
            if any(rol.es_gerente for rol in roles):
                raise ValidationError("El rol de gerente no se puede asignar.")
            for rol in roles:
                if rol.baja:
                    raise ValidationError(
                        f"No se puede asignar el rol {rol.nombre_rol}: está dado de baja."
                    )
            self.roles.set(roles)
        return self

    def dar_baja(self):
        """
        Da de baja al usuario, de forma lógica: conserva sus datos y sus roles.
        Solo un usuario activo, y nunca el usuario gerente.
        """
        with transaction.atomic():
            list(type(self).objects.select_for_update().filter(pk=self.pk))
            self.refresh_from_db()
            if any(rol.es_gerente for rol in self.roles.all()):
                raise ValidationError("El usuario gerente no se puede dar de baja.")
            if not self.is_active:
                raise ValidationError("No se puede dar de baja: el usuario no está activo.")
            self.estado = self.Estado.INACTIVO
            self.baja = True
            self.save(update_fields=["estado", "baja"])
        return self

    def reactivar(self):
        """
        Vuelve a dejar activa una cuenta dada de baja, con sus datos, su
        contraseña, su cuenta de Google vinculada y los roles que todavía
        tiene (un rol dado de baja ya se le quitó). Solo una cuenta inactiva.
        """
        with transaction.atomic():
            list(type(self).objects.select_for_update().filter(pk=self.pk))
            self.refresh_from_db()
            if self.estado != self.Estado.INACTIVO:
                raise ValidationError("El usuario no está dado de baja.")
            self.estado = self.Estado.ACTIVO
            self.baja = False
            self.save(update_fields=["estado", "baja"])
        return self


class Registro(models.Model):
    """
    El registro de una cuenta, desde que el solicitante acepta sus datos hasta
    que confirma su correo con el enlace que recibe. Mientras está sin
    confirmar no existe ninguna cuenta: el gerente no lo ve y no se puede
    iniciar sesión. Queda como constancia: no se borra.
    """

    class Estado(models.TextChoices):
        SIN_CONFIRMAR = "Sin confirmar", "Sin confirmar"
        CONFIRMADO = "Confirmado", "Confirmado"
        VENCIDO = "Vencido", "Vencido"

    # Los mismos largos que los datos del usuario: las reglas son las suyas.
    nombre_registro = models.CharField("nombre", max_length=50)
    apellido_registro = models.CharField("apellido", max_length=50)
    dni_registro = models.CharField("DNI", max_length=15)
    correo_registro = models.CharField("correo electrónico", max_length=80)
    telefono_registro = models.CharField("teléfono", max_length=20)
    direccion_registro = models.CharField("dirección", max_length=100)
    # Ya cifrada, como la del usuario.
    contrasena_registro = models.CharField("contraseña", max_length=128)
    fecha_hora_registro = models.DateTimeField("fecha y hora del registro")
    estado = models.CharField(
        "estado", max_length=13, choices=Estado.choices, default=Estado.SIN_CONFIRMAR
    )

    class Meta:
        verbose_name = "registro"
        verbose_name_plural = "registros"
        constraints = [
            # Un solo registro sin confirmar por DNI y uno por correo; los
            # confirmados y los vencidos pueden repetirse.
            models.UniqueConstraint(
                fields=["dni_registro"],
                condition=Q(estado="Sin confirmar"),
                name="registro_dni_sin_confirmar_unico",
            ),
            models.UniqueConstraint(
                fields=["correo_registro"],
                condition=Q(estado="Sin confirmar"),
                name="registro_correo_sin_confirmar_unico",
            ),
        ]

    def __str__(self):
        return f"{self.nombre_registro} {self.apellido_registro} ({self.estado})"

    def clean(self):
        """
        No puede haber otro registro sin confirmar, dentro de su hora, con el
        mismo DNI ni con el mismo correo. Revisa los dos datos juntos.
        """
        vigentes = (
            type(self)
            .objects.filter(
                estado=self.Estado.SIN_CONFIRMAR,
                fecha_hora_registro__gte=timezone.now() - timedelta(hours=1),
            )
            .exclude(pk=self.pk)
        )
        errores = {}
        if vigentes.filter(dni_registro=self.dni_registro).exists():
            errores["dni_registro"] = "Ya existe una cuenta pendiente de confirmación con ese DNI."
        if vigentes.filter(correo_registro=self.correo_registro).exists():
            errores["correo_registro"] = (
                "Ya existe una cuenta pendiente de confirmación con ese correo."
            )
        if errores:
            raise ValidationError(errores)

    @classmethod
    def validar_registro(cls, nombre, apellido, dni, correo, telefono, direccion, contrasena):
        """
        Controla los datos de un registro sin guardar nada. Primero, las reglas
        del usuario y las cuentas que ya existen (Usuario.validar_registro);
        después, en el DNI y el correo que no tuvieron error, los registros sin
        confirmar. Informa todos los errores juntos, con los nombres de los datos
        del usuario (los de la contraseña, en password), como la pantalla del
        registro. Si están bien, devuelve el registro armado, todavía sin
        guardar, con los datos sin los espacios de los extremos.
        """
        errores = {}
        try:
            Usuario.validar_registro(nombre, apellido, dni, correo, telefono, direccion, contrasena)
        except ValidationError as error:
            errores = error.message_dict
        registro = cls(
            nombre_registro=nombre.strip(),
            apellido_registro=apellido.strip(),
            dni_registro=dni.strip(),
            correo_registro=correo.strip(),
            telefono_registro=telefono.strip(),
            direccion_registro=direccion.strip(),
            fecha_hora_registro=timezone.now(),
            estado=cls.Estado.SIN_CONFIRMAR,
        )
        try:
            registro.clean()
        except ValidationError as error:
            for campo, mensajes in error.message_dict.items():
                dato = campo.replace("_registro", "_usuario")
                if dato not in errores:
                    errores[dato] = mensajes
        if errores:
            raise ValidationError(errores)
        return registro

    @classmethod
    def registrar(cls, nombre, apellido, dni, correo, telefono, direccion, contrasena):
        """
        Guarda el registro sin confirmar, con la contraseña cifrada y la fecha y
        hora del momento, y lo devuelve. Antes vence los registros que pasaron
        su hora, que así ya no bloquean sus datos. Si algún dato es inválido,
        informa todos los errores y no guarda nada.

        Si otro registro con el mismo DNI o el mismo correo se guardó mientras
        tanto, la base lo rechaza: se vuelve a controlar, para informar el dato
        repetido.
        """
        cls.vencer()
        registro = cls.validar_registro(
            nombre, apellido, dni, correo, telefono, direccion, contrasena
        )
        registro.contrasena_registro = make_password(contrasena)
        try:
            with transaction.atomic():
                registro.save()
        except IntegrityError:
            cls.validar_registro(nombre, apellido, dni, correo, telefono, direccion, contrasena)
            raise
        return registro

    def codigo(self):
        """
        El código del enlace del correo: identifica al registro y lo firma el
        sistema, así que no se puede inventar ni alterar.
        """
        return signing.dumps(self.pk, salt="usuarios.registro")

    @classmethod
    def confirmar(cls, codigo):
        """
        Confirma el registro del código: da de alta la cuenta pendiente con sus
        datos y su contraseña, con el rol Empleado, pasa el registro a
        Confirmado y devuelve la cuenta, todo junto. Si el código no vale, si
        el registro ya no está sin confirmar o si pasó su hora (entonces queda
        Vencido), lo rechaza y no da de alta nada. Si mientras tanto se creó
        otra cuenta con su DNI o su correo, también lo rechaza y lo vence.
        """
        from apps.auditoria.servicios import registrar_log

        from .auditoria import del_registro, del_usuario, vencer_con_log

        invalido = "El enlace de confirmación no es válido o venció. Regístrese nuevamente."
        try:
            pk = signing.loads(codigo, salt="usuarios.registro")
        except signing.BadSignature:
            raise ValidationError(invalido) from None
        usuario = None
        with transaction.atomic():
            # Dos confirmaciones del mismo registro a la vez se hacen de a una.
            registro = cls.objects.select_for_update().filter(pk=pk).first()
            if registro is None or registro.estado != cls.Estado.SIN_CONFIRMAR:
                raise ValidationError(invalido)
            anterior = del_registro(registro)
            if timezone.now() <= registro.fecha_hora_registro + timedelta(hours=1):
                usuario = Usuario(
                    nombre_usuario=registro.nombre_registro,
                    apellido_usuario=registro.apellido_registro,
                    dni_usuario=registro.dni_registro,
                    correo_usuario=registro.correo_registro,
                    telefono_usuario=registro.telefono_registro,
                    direccion_usuario=registro.direccion_registro,
                    password=registro.contrasena_registro,
                    estado=Usuario.Estado.PENDIENTE,
                )
                rol = Usuario._meta.get_field("roles").related_model
                empleado = [r for r in rol.objects.filter(baja=False) if r.es_empleado]
                try:
                    with transaction.atomic():
                        usuario.full_clean(exclude=["password"])
                        usuario.save()
                        usuario.roles.set(empleado)
                except (ValidationError, IntegrityError):
                    usuario = None
            if usuario is None:
                vencer_con_log(registro)
            else:
                # El registro confirmado, la cuenta pendiente y su log, juntos.
                registro.estado = cls.Estado.CONFIRMADO
                registro.save(update_fields=["estado"])
                registrar_log(
                    "Confirmación de correo",
                    None,
                    anterior,
                    {**del_registro(registro), **del_usuario(usuario)},
                )
        if usuario is None:
            raise ValidationError(invalido)
        return usuario

    @classmethod
    def vencer(cls):
        """
        Pasa a Vencido los registros sin confirmar que pasaron su hora, de a uno
        y cada uno con su log. Si uno falla, queda como estaba, la falla queda
        en el registro del servidor y se sigue con los demás.
        """
        from apps.comun.operaciones import operacion_realizada

        from .auditoria import vencer_con_log

        vencidos = cls.objects.filter(
            estado=cls.Estado.SIN_CONFIRMAR,
            fecha_hora_registro__lt=timezone.now() - timedelta(hours=1),
        ).order_by("pk")
        for pk, correo in list(vencidos.values_list("pk", "correo_registro")):
            try:
                with transaction.atomic():
                    registro = (
                        cls.objects.select_for_update()
                        .filter(pk=pk, estado=cls.Estado.SIN_CONFIRMAR)
                        .first()
                    )
                    if registro is not None:
                        vencer_con_log(registro)
            except Exception as falla:
                fallas.exception("No se pudo vencer el registro %s.", pk)
                operacion_realizada.send_robust(
                    sender=None,
                    usuario=None,
                    operacion="Vencimiento de registro",
                    detalle=correo,
                    exito=False,
                    error=str(falla),
                )
