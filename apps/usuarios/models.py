from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from .managers import UsuarioManager


class Usuario(AbstractUser):
    ROL_CHOICES = [
        ("gerente", "Gerente"),
        ("empleado", "Empleado"),
    ]

    # Se elimina username: la autenticación se hace por correo (RF-17)
    username = None

    email = models.EmailField(_("correo electrónico"), unique=True)
    dni = models.CharField(max_length=20, unique=True, blank=True, null=True)
    telefono = models.CharField(max_length=30, blank=True)
    direccion = models.CharField(max_length=255, blank=True)
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default="empleado")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # email y password ya son requeridos por definición

    objects = UsuarioManager()

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
