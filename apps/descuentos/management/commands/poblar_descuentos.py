"""
Comando para poblar los descuentos con datos de prueba.

Uso:
    python manage.py poblar_descuentos
    python manage.py poblar_descuentos --limpiar

Carga descuentos por plazo y descuentos por expiración, dados de alta con las
mismas operaciones que las pantallas. Los de expiración se cargan sobre algunos
de los productos expirables que tienen lotes, no todos: los lotes son del
producto y los carga poblar_inventario.

Depende de que el inventario ya tenga productos cargados (ver el comando
poblar_inventario).

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

import random

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento
from apps.inventario.models import ProductoEmpaquetado

# ----------------------------------------------------------------------------
# Catálogo de descuentos por plazo de ejemplo
#
# Cada entrada define: (nombre, porcentaje, día de inicio, mes de inicio,
# día de fin, mes de fin, si queda activo)
#
# Algunos cruzan el fin de año (la liquidación de verano, las fiestas) y otros
# quedan desactivados, para poder probar esos casos sin tener que crearlos a
# mano. Con los 15 por expiración suman 30 descuentos.
# ----------------------------------------------------------------------------
CATALOGO = [
    ("Liquidación de verano", 30, 15, 12, 5, 3, True),
    ("Rebajas de otoño", 20, 1, 4, 30, 4, True),
    ("Ofertas de invierno", 25, 1, 6, 31, 7, True),
    ("Semana de la construcción", 15, 1, 9, 15, 9, True),
    ("Aniversario Gama Gestión", 40, 10, 10, 20, 10, True),
    ("Black Friday ferretero", 35, 20, 11, 30, 11, False),
    ("Vuelta a clases", 10, 15, 2, 10, 3, True),
    ("Mes de la pintura", 20, 1, 5, 31, 5, True),
    ("Hot Sale ferretero", 30, 10, 5, 15, 5, False),
    ("Día del padre", 15, 10, 6, 21, 6, True),
    ("Semana de la electricidad", 12, 5, 8, 12, 8, True),
    ("Liquidación de stock", 45, 1, 8, 31, 8, True),
    ("Primavera en el jardín", 25, 21, 9, 21, 10, True),
    ("Cyber Monday ferretero", 25, 1, 11, 3, 11, True),
    ("Fiestas de fin de año", 20, 20, 12, 6, 1, True),
]

# Cuántos descuentos por expiración se crean, sobre los primeros expirables con lotes.
CANTIDAD_POR_EXPIRACION = 15

MIN_PRODUCTOS_POR_DESCUENTO = 3
MAX_PRODUCTOS_POR_DESCUENTO = 10


class Command(BaseCommand):
    help = "Carga descuentos por plazo y por expiración de prueba, sobre productos ya existentes."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Elimina todos los descuentos antes de cargar (los lotes son del producto).",
        )

    # La transacción atómica garantiza que la carga se complete entera o no se
    # aplique nada.
    @transaction.atomic
    def handle(self, *args, **opciones):
        if opciones["limpiar"]:
            borrados = Descuento.objects.count()
            Descuento.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"Eliminados {borrados} descuentos."))

        activos = list(ProductoEmpaquetado.objects.filter(baja=False).order_by("pk"))
        if not activos:
            raise CommandError(
                "No hay productos activos en el inventario. Ejecute primero "
                "'python manage.py poblar_inventario' antes de poblar los descuentos."
            )

        # Semilla fija: dos ejecuciones generan los mismos descuentos, para poder
        # reproducir un problema encontrado en pantalla.
        random.seed(42)

        plazos = self._crear_plazos(activos)
        expiracion = self._crear_expiracion()

        self.stdout.write(
            self.style.SUCCESS(
                f"Se crearon {plazos} descuentos por plazo y {expiracion} por expiración."
            )
        )

    def _crear_plazos(self, activos):
        """
        Crea los descuentos por plazo del catálogo, cada uno sobre algunos
        productos activos. Se omite un descuento si ya existe uno con el mismo
        nombre, para no duplicarlo si el comando se ejecuta de nuevo.
        """
        creados = 0
        for nombre, porcentaje, d_ini, m_ini, d_fin, m_fin, activo in CATALOGO:
            cantidad = random.randint(  # nosec B311
                min(len(activos), MIN_PRODUCTOS_POR_DESCUENTO),
                min(len(activos), MAX_PRODUCTOS_POR_DESCUENTO),
            )
            elegidos = random.sample(activos, cantidad)  # nosec B311
            if DescPorPlazo.objects.filter(nombre_desc=nombre, baja=False).exists():
                continue
            descuento = DescPorPlazo.crear(elegidos, nombre, porcentaje, d_ini, m_ini, d_fin, m_fin)
            if not activo:
                descuento.desactivar()
            creados += 1
        return creados

    def _crear_expiracion(self):
        """
        Crea un descuento por expiración para los primeros productos
        expirables con lotes (siempre los mismos, no todos). Se omiten los que
        ya tienen uno, para no duplicarlo si el comando se ejecuta de nuevo. La anticipación
        se elige con el lote que vence primero: en uno sí y en otro no lo
        alcanza, para revisar en las pantallas un descuento activo y uno
        inactivo.
        """
        hoy = timezone.localdate()
        expirables = ProductoEmpaquetado.objects.filter(es_expirable=True, baja=False).order_by(
            "pk"
        )
        con_lotes = [producto for producto in expirables if producto.lotes.exists()]
        creados = 0
        for indice, producto in enumerate(con_lotes[:CANTIDAD_POR_EXPIRACION]):
            porcentaje = random.choice([10, 15, 20, 25])  # nosec B311
            if DescPorExpiracion.objects.filter(producto=producto, baja=False).exists():
                continue
            faltan = (producto.lotes.first().fecha_expiracion - hoy).days
            dias = max(2, faltan) if indice % 2 == 0 else max(2, faltan - 5)
            DescPorExpiracion.crear(
                f"Vencimiento {producto.nombre}"[:50], porcentaje, dias, producto
            )
            creados += 1
        return creados
