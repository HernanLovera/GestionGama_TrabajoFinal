"""
Modelos del módulo de Usuarios — Gestión Gama.

El usuario del sistema, con sus datos, su estado, su contraseña cifrada y sus
roles, y sus operaciones: el registro (queda pendiente, con el rol Empleado),
la confirmación o el rechazo del registro, la modificación de sus datos y de sus
roles, y la baja, que es lógica.
"""

import re

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.contrib.auth.password_validation import (
    CommonPasswordValidator,
    NumericPasswordValidator,
    UserAttributeSimilarityValidator,
)
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator, RegexValidator
from django.db import IntegrityError, models, transaction
from django.db.models import Q

from .managers import UsuarioManager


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
    def registrar(cls, nombre, apellido, dni, correo, telefono, direccion, contrasena):
        """
        Registra una cuenta pendiente de confirmación, con el rol Empleado, y la
        devuelve. Los datos se guardan sin los espacios de los extremos; la
        contraseña, tal cual y cifrada. Si algún dato es inválido, informa todos
        los errores juntos, cada uno en su dato, y no registra nada.

        Si otro registro con el mismo DNI o el mismo correo se guardó mientras
        tanto, la base lo rechaza: se vuelve a validar, para informar el error
        del dato repetido.
        """
        usuario = cls.validar_registro(
            nombre, apellido, dni, correo, telefono, direccion, contrasena
        )
        usuario.set_password(contrasena)
        rol = cls._meta.get_field("roles").related_model
        empleado = [r for r in rol.objects.filter(baja=False) if r.es_empleado]
        try:
            with transaction.atomic():
                usuario.save()
                usuario.roles.set(empleado)
        except IntegrityError:
            usuario.full_clean(exclude=["password"])
            raise
        return usuario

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
