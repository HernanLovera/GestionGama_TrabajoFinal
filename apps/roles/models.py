"""
Modelos del módulo de Roles — Gestión Gama.

Los permisos del sistema, uno por operación, y los roles que los agrupan. Los
permisos son fijos: los carga la migración y ninguna pantalla los crea, los
modifica ni los borra. Un rol se da de alta con al menos un permiso; después
solo se modifican su nombre y su descripción, y su baja es lógica.

El rol de gerente (el del id 1) existe desde el principio, tiene todos los
permisos y no se puede modificar, dar de baja ni eliminar. El rol Empleado (el del
id 2) tampoco se puede dar de baja ni eliminar, pero sí modificar.
"""

from django.core.exceptions import ValidationError
from django.db import IntegrityError, models, transaction
from django.db.models import Q
from django.db.models.functions import Lower

from apps.usuarios.servicios import revocar_rol


class Permiso(models.Model):
    """
    Una operación del sistema que se le puede permitir a un rol. El sistema lo
    identifica por su nombre al controlarlo (por ejemplo,
    "inventario.alta_marca"), así que el nombre no se repite.
    """

    nombre = models.CharField("nombre", max_length=50, unique=True)
    descripcion = models.CharField("descripción", max_length=500)

    class Meta:
        verbose_name = "permiso"
        verbose_name_plural = "permisos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Rol(models.Model):
    """
    Un rol de usuario, con los permisos que otorga. El nombre no se repite
    entre los roles activos, sin distinguir mayúsculas: el de un rol dado de
    baja se puede volver a usar.
    """

    nombre_rol = models.CharField(
        "nombre",
        max_length=50,
        error_messages={
            "blank": "El nombre es obligatorio.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
        },
    )
    descripcion = models.CharField(
        "descripción",
        max_length=500,
        error_messages={
            "blank": "La descripción es obligatoria.",
            "max_length": "La descripción no puede superar los 500 caracteres.",
        },
    )
    permisos = models.ManyToManyField(Permiso, related_name="roles", verbose_name="permisos")
    baja = models.BooleanField("dado de baja", default=False)

    class Meta:
        verbose_name = "rol"
        verbose_name_plural = "roles"
        ordering = ["nombre_rol"]
        constraints = [
            models.UniqueConstraint(
                Lower("nombre_rol"),
                condition=Q(baja=False),
                name="rol_nombre_unico_entre_activos",
                violation_error_message="Ya existe un rol con ese nombre.",
            ),
        ]

    def __str__(self):
        return self.nombre_rol

    @property
    def es_gerente(self):
        """Indica si es el rol de gerente, que la migración crea con el id 1."""
        return self.pk == 1

    @property
    def es_empleado(self):
        """Indica si es el rol Empleado, que la migración crea con el id 2."""
        return self.pk == 2

    def validate_constraints(self, exclude=None):
        """
        La unicidad del nombre la controla una restricción de la base. Django
        la informa como error general porque compara el nombre en minúsculas;
        se informa en el nombre.

        La baja se tiene en cuenta aunque el formulario no la edite (por
        ejemplo, en el admin): sin ella, Django no controlaría la unicidad.
        """
        if exclude:
            exclude = set(exclude) - {"baja"}
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as error:
            raise ValidationError({"nombre_rol": error.messages}) from error

    @classmethod
    def crear(cls, nombre_rol, descripcion, permisos):
        """
        Registra un rol activo con ese nombre y esa descripción, sin los
        espacios de los extremos, y con los permisos recibidos, y lo devuelve.
        Si algún dato es inválido o no recibe ningún permiso, informa todos los
        errores juntos, cada uno en su dato, y no registra nada.

        Si otro alta con el mismo nombre se registró mientras tanto, la base lo
        rechaza: se vuelve a validar, para informar el error del nombre
        repetido.
        """
        rol = cls(nombre_rol=nombre_rol.strip(), descripcion=descripcion.strip())
        permisos = list(permisos)
        errores = {}
        try:
            rol.full_clean()
        except ValidationError as error:
            errores = error.message_dict
        if not permisos:
            errores["permisos"] = ["El rol debe tener al menos un permiso."]
        if errores:
            raise ValidationError(errores)
        try:
            with transaction.atomic():
                rol.save()
                rol.permisos.set(permisos)
        except IntegrityError:
            rol.full_clean()
            raise
        return rol

    def modificar(self, nombre_rol, descripcion, permisos):
        """
        Modifica el nombre y la descripción, sin los espacios de los extremos, y
        los permisos: el rol queda exactamente con los recibidos, que deben ser
        al menos uno. Devuelve el rol. Como los permisos se consultan en cada
        pedido, el cambio se aplica en el momento a quienes tienen el rol.

        Se hace con el rol bloqueado y releído, para que una baja simultánea no
        se pierda: el rol de gerente y un rol dado de baja no se modifican. Si
        algún dato es inválido, informa todos los errores juntos, cada uno en su
        dato, y no cambia nada.
        """
        permisos = list(permisos)
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.es_gerente:
                    raise ValidationError("El rol de gerente no se puede modificar.")
                if self.baja:
                    raise ValidationError("No se puede modificar: el rol está dado de baja.")
                self.nombre_rol = nombre_rol.strip()
                self.descripcion = descripcion.strip()
                errores = {}
                try:
                    self.full_clean()
                except ValidationError as error:
                    errores = error.message_dict
                if not permisos:
                    errores["permisos"] = ["El rol debe tener al menos un permiso."]
                if errores:
                    raise ValidationError(errores)
                try:
                    with transaction.atomic():
                        self.save(update_fields=["nombre_rol", "descripcion"])
                        self.permisos.set(permisos)
                except IntegrityError:
                    self.full_clean()
                    raise
        except ValidationError:
            self.refresh_from_db()
            raise
        return self

    def dar_baja(self):
        """
        Da de baja el rol, de forma lógica: conserva sus datos y sus permisos.
        Se lo revoca a todos los usuarios que lo tenían, en la misma
        transacción: si la revocación falla, la baja se deshace. El rol de
        gerente y un rol ya dado de baja no se dan de baja.

        Se hace con el rol bloqueado y releído, para que dos operaciones
        simultáneas sobre el mismo rol se hagan de a una.
        """
        try:
            with transaction.atomic():
                list(type(self).objects.select_for_update().filter(pk=self.pk))
                self.refresh_from_db()
                if self.es_gerente:
                    raise ValidationError("El rol de gerente no se puede dar de baja.")
                if self.es_empleado:
                    raise ValidationError("El rol de empleado no se puede dar de baja.")
                if self.baja:
                    raise ValidationError("El rol ya está dado de baja.")
                self.baja = True
                self.save(update_fields=["baja"])
                revocar_rol(self)
        except Exception:
            self.refresh_from_db()
            raise
        return self

    def delete(self, *args, **kwargs):
        """El rol de gerente y el rol Empleado no se eliminan."""
        if self.es_gerente:
            raise ValidationError("El rol de gerente no se puede eliminar.")
        if self.es_empleado:
            raise ValidationError("El rol de empleado no se puede eliminar.")
        return super().delete(*args, **kwargs)
