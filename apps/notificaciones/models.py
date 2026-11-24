"""
Modelo del módulo de Notificaciones — Gestión Gama.

Las notificaciones de lo que pasa en el sistema (qué operación, quién la hizo y
si salió bien) y a quién le llega cada una: a cada usuario por su canal
personal, o al gerente por el canal "Gestión", donde recibe todas. Cada
destinatario la lee por su cuenta. A diferencia de los logs, no se conservan:
el sistema las borra al mes.
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Notificacion(models.Model):
    """
    Un aviso de una operación: el texto que se muestra, qué operación fue,
    quién la hizo (el usuario, o el sistema), si salió bien y cuándo.
    """

    mensaje = models.CharField("mensaje", max_length=4000)
    operacion = models.CharField("operación", max_length=200)
    # Sin restricción en la base, como en el log: borrar al usuario no está
    # impedido por sus notificaciones ni las modifica; quedan con su número y
    # su nombre.
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.DO_NOTHING,
        db_constraint=False,
        null=True,
        blank=True,
        related_name="notificaciones_causadas",
        verbose_name="usuario",
    )
    nombre_usuario = models.CharField("nombre del usuario", max_length=101)
    exito = models.BooleanField("salió bien")
    fecha_hora = models.DateTimeField("fecha y hora")

    class Meta:
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"
        constraints = [
            models.CheckConstraint(condition=~Q(mensaje=""), name="notificacion_con_mensaje"),
            models.CheckConstraint(condition=~Q(operacion=""), name="notificacion_con_operacion"),
            models.CheckConstraint(
                condition=Q(usuario__isnull=False) | Q(nombre_usuario="Sistema"),
                name="notificacion_sistema_sin_usuario",
            ),
        ]

    def __str__(self):
        return f"{self.pk} — {self.operacion}"

    def clean(self):
        """Sin usuario, la notificación es del sistema: su nombre es "Sistema"."""
        if self.usuario_id is None and self.nombre_usuario != "Sistema":
            raise ValidationError(
                {
                    "nombre_usuario": (
                        'Una notificación sin usuario es del sistema: su nombre es "Sistema".'
                    )
                }
            )


class UsuarioNotificacion(models.Model):
    """
    Una notificación que le llega a un usuario por un canal (el suyo personal o
    "Gestión", el del gerente), con si ya la leyó. Cada uno la lee por su
    cuenta, y le llega una sola vez por cada canal.
    """

    class Canal(models.TextChoices):
        PERSONAL = "Personal", "Personal"
        GESTION = "Gestión", "Gestión"

    notificacion = models.ForeignKey(
        Notificacion,
        on_delete=models.CASCADE,
        related_name="destinatarios",
        verbose_name="notificación",
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notificaciones",
        verbose_name="usuario",
    )
    canal = models.CharField("canal", max_length=20, choices=Canal.choices)
    leida = models.BooleanField("leída", default=False)

    class Meta:
        verbose_name = "Destinatario de la notificación"
        verbose_name_plural = "Destinatarios de la notificación"
        constraints = [
            models.CheckConstraint(
                condition=Q(canal__in=["Personal", "Gestión"]),
                name="destinatario_canal_valido",
            ),
            models.UniqueConstraint(
                fields=["notificacion", "usuario", "canal"],
                name="notificacion_una_vez_por_canal",
            ),
        ]

    def __str__(self):
        return f"{self.notificacion} — {self.usuario_id} ({self.canal})"
