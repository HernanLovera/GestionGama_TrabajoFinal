"""
Comando para poblar los clientes de ejemplo.

Uso:
    python manage.py poblar_clientes

Da de alta dos clientes activos, con los datos que dictó el autor, con la
misma operación que la pantalla (Cliente.crear), que no manda correo. Se omite
el cliente que ya existe con ese DNI, para que el comando pueda ejecutarse
varias veces.

Los datos son de ejemplo y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.clientes.models import Cliente

# Nombre, apellido, DNI, correo y teléfono.
CLIENTES = (
    ("Ricardo Hernan", "Lovera", "42365000", "pruebasgama64@gmail.com", "3764333444"),
    ("Maria Graciela", "Fernandez", "41137975", "emailplaceholder@gmail.com", "3764111222"),
)


class Command(BaseCommand):
    help = "Carga los dos clientes de ejemplo."

    @transaction.atomic
    def handle(self, *args, **opciones):
        creados = 0
        for nombre, apellido, dni, correo, telefono in CLIENTES:
            if Cliente.objects.filter(dni_cliente=dni).exists():
                continue
            Cliente.crear(nombre, apellido, dni, correo, telefono)
            creados += 1
        self.stdout.write(self.style.SUCCESS(f"Clientes creados: {creados}."))
