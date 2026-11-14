from django.contrib.auth.base_user import BaseUserManager
from django.core.exceptions import ValidationError
from django.db import transaction


class UsuarioManager(BaseUserManager):
    """Manager del usuario, que se identifica por su correo."""

    use_in_migrations = True

    def create_superuser(self, correo_usuario, password=None, **datos):
        """
        Crea el gerente inicial de la ferretería, con el comando de Django para
        crear el superusuario: activo, con el rol de gerente y acceso al admin.
        Hay un solo usuario gerente: si ya existe, no se crea otro.
        """
        rol = self.model._meta.get_field("roles").related_model
        gerente = [r for r in rol.objects.all() if r.es_gerente]
        if self.model.objects.filter(roles__in=gerente).exists():
            raise ValidationError("Ya existe el usuario gerente.")
        usuario = self.model(
            correo_usuario=correo_usuario,
            estado=self.model.Estado.ACTIVO,
            is_staff=True,
            is_superuser=True,
            **datos,
        )
        usuario.full_clean(exclude=["password"])
        usuario.set_password(password)
        with transaction.atomic():
            usuario.save(using=self._db)
            usuario.roles.set(gerente)
        return usuario
