"""
Modelos del módulo de Usuarios — Gestión Gama.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from .managers import UsuarioManager


class Usuario(AbstractUser):
    """
    Usuario del sistema.

    Reemplaza al modelo por defecto de Django para autenticar por correo
    electrónico en lugar de nombre de usuario (RF-17), lo cual además facilita
    la integración con el ingreso mediante cuenta de Google (CU-23, CU-24).
    """

    ROL_CHOICES = [
        ("gerente", "Gerente"),
        ("empleado", "Empleado"),
    ]

    class Tema(models.TextChoices):
        """
        Tema visual de la interfaz (RNF-10).

        Se almacena en el perfil del usuario y no en el navegador porque el
        equipo del local es compartido entre el gerente y el empleado: con la
        preferencia guardada en localStorage, la elección de uno le quedaría
        aplicada al otro.
        """

        OSCURO = "oscuro", "Oscuro"
        CLARO = "claro", "Claro"

    # Se elimina username: la autenticación se hace por correo (RF-17)
    username = None

    email = models.EmailField(_("correo electrónico"), unique=True)
    dni = models.CharField(max_length=20, unique=True, blank=True, null=True)
    telefono = models.CharField(max_length=30, blank=True)
    direccion = models.CharField(max_length=255, blank=True)
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default="empleado")

    tema = models.CharField(
        _("tema de la interfaz"),
        max_length=10,
        choices=Tema.choices,
        default=Tema.OSCURO,
        help_text="Preferencia visual del usuario. Se aplica en todas las pantallas.",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # email y password ya son requeridos por definición

    objects = UsuarioManager()

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
