"""
Comando para poblar los descuentos por plazo con datos de prueba.

Uso:
    python manage.py poblar_descuentos
    python manage.py poblar_descuentos --limpiar

Carga únicamente descuentos por plazo (RF-08). Los descuentos por
expiración quedan afuera a propósito: dependen de lotes con fechas de
vencimiento concretas, y esos conviene cargarlos a mano para cada caso de
prueba en particular, en vez de generarlos con fechas ficticias.

Depende de que el inventario ya tenga productos cargados (ver el comando
poblar_inventario): cada descuento por plazo necesita al menos un producto
al que aplicarse.

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en
el entorno del negocio.
"""

import random

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.descuentos.models import DescuentoPlazo
from apps.inventario.models import Producto

# ----------------------------------------------------------------------------
# Catálogo de descuentos por plazo de ejemplo
#
# Cada entrada define: (nombre, porcentaje, día de inicio, mes de inicio,
# día de fin, mes de fin, si arranca activado)
#
# Uno de ellos cruza el fin de año (la liquidación de verano) y otro arranca
# desactivado, para poder probar esos dos casos sin tener que crearlos a mano.
# ----------------------------------------------------------------------------
CATALOGO = [
    ("Liquidación de verano", 30, 15, 12, 5, 3, True),
    ("Rebajas de otoño", 20, 1, 4, 30, 4, True),
    ("Ofertas de invierno", 25, 1, 6, 31, 7, True),
    ("Semana de la construcción", 15, 1, 9, 15, 9, True),
    ("Aniversario Gama Gestión", 40, 10, 10, 20, 10, True),
    ("Black Friday ferretero", 35, 20, 11, 30, 11, False),
]

MIN_PRODUCTOS_POR_DESCUENTO = 3
MAX_PRODUCTOS_POR_DESCUENTO = 10


class Command(BaseCommand):
    help = "Carga descuentos por plazo de prueba, aplicados sobre productos ya existentes."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Elimina todos los descuentos por plazo existentes antes de cargar.",
        )

    # La transacción atómica garantiza que la carga se complete entera o no se
    # aplique nada. Si falla a mitad de camino, la base queda como estaba y no
    # con la mitad de los descuentos cargados.
    @transaction.atomic
    def handle(self, *args, **opciones):
        if opciones["limpiar"]:
            borrados, _ = DescuentoPlazo.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"Eliminados {borrados} descuentos por plazo."))

        productos = list(Producto.objects.filter(activo=True))

        if not productos:
            raise CommandError(
                "No hay productos activos en el inventario. Ejecute primero "
                "'python manage.py poblar_inventario' antes de poblar los descuentos."
            )

        # Semilla fija: garantiza que dos ejecuciones generen exactamente los
        # mismos descuentos y la misma selección de productos. Sin esto, cada
        # corrida daría combinaciones distintas, lo que dificulta reproducir
        # un problema encontrado en pantalla.
        random.seed(42)

        creados = self._crear_descuentos(productos)

        self.stdout.write(self.style.SUCCESS(f"Se crearon {creados} descuentos por plazo."))
        self.stdout.write(f"Total de descuentos por plazo: {DescuentoPlazo.objects.count()}.")

    def _crear_descuentos(self, productos):
        """
        Crea los descuentos del catálogo, cada uno sobre un subconjunto
        aleatorio de los productos existentes.

        Se omite un descuento si ya existe uno con el mismo nombre, para que
        el comando pueda ejecutarse varias veces sin duplicar filas cuando
        no se pide --limpiar.
        """
        creados = 0

        for nombre, porcentaje, dia_inicio, mes_inicio, dia_fin, mes_fin, activo in CATALOGO:
            if DescuentoPlazo.objects.filter(nombre__iexact=nombre).exists():
                continue

            tope = min(len(productos), MAX_PRODUCTOS_POR_DESCUENTO)
            piso = min(len(productos), MIN_PRODUCTOS_POR_DESCUENTO)
            cantidad = random.randint(piso, tope)  # nosec B311
            elegidos = random.sample(productos, cantidad)  # nosec B311

            descuento = DescuentoPlazo.objects.create(
                nombre=nombre,
                porcentaje_desc=porcentaje,
                dia_inicio=dia_inicio,
                mes_inicio=mes_inicio,
                dia_fin=dia_fin,
                mes_fin=mes_fin,
                estado_descuento=activo,
            )
            descuento.productos_afectados.set(elegidos)
            creados += 1

        return creados
