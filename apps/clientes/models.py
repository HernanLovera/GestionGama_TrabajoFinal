"""
Modelos del módulo de Clientes — Gestión Gama.

Por ahora solo existe la tabla, con todas sus columnas, para que las ventas y
las reservas puedan apuntar a sus clientes. Las operaciones y las pantallas se
agregan con el módulo de clientes.
"""

from django.db import models


class Cliente(models.Model):
    """Cliente registrado de la ferretería. La baja es lógica."""

    nombre_cliente = models.CharField("nombre", max_length=50)
    apellido_cliente = models.CharField("apellido", max_length=50)
    dni_cliente = models.CharField("DNI", max_length=15, unique=True)
    correo_cliente = models.CharField("correo electrónico", max_length=100)
    telefono_cliente = models.CharField("teléfono", max_length=20, unique=True)
    baja = models.BooleanField("dado de baja", default=False)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return f"{self.apellido_cliente}, {self.nombre_cliente}"
