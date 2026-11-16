"""
Revisa una vez la casilla de los catálogos, sin esperar a la tarea programada:
    python manage.py revisar_catalogos
"""

from django.core.management.base import BaseCommand

from apps.proveedores.buzon import revisar_catalogos


class Command(BaseCommand):
    help = "Revisa la casilla de los catálogos y procesa los que mandaron los proveedores."

    def handle(self, *args, **options):
        revisados = revisar_catalogos()
        if revisados is None:
            self.stdout.write(
                "No se revisó la casilla: no está configurada, hay otra revisión en curso o no "
                "se pudo conectar (el detalle queda en el registro)."
            )
        else:
            self.stdout.write(f"Correos revisados: {revisados}.")
