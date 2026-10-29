"""
Comando para poblar los descuentos con datos de prueba.

Uso:
    python manage.py poblar_descuentos
    python manage.py poblar_descuentos --limpiar

Carga descuentos por plazo y descuentos por expiración, dados de alta con las
mismas operaciones que las pantallas (crear, asociar_lotes). Los de expiración
se cargan sobre algunos de los productos expirables, no todos, con sus lotes
fechados a partir de hoy.

Depende de que el inventario ya tenga productos cargados (ver el comando
poblar_inventario).

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento
from apps.inventario.models import Producto, ProductoEmpaquetado

# ----------------------------------------------------------------------------
# Catálogo de descuentos por plazo de ejemplo
#
# Cada entrada define: (nombre, porcentaje, día de inicio, mes de inicio,
# día de fin, mes de fin, si queda activo)
#
# Uno de ellos cruza el fin de año (la liquidación de verano) y otro queda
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
    help = "Carga descuentos por plazo y por expiración de prueba, sobre productos ya existentes."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Elimina todos los descuentos (y sus lotes) antes de cargar.",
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
        productos activos. Al primero se le agrega además un producto dado de
        baja, como si se hubiera dado de baja después: la consulta lo muestra
        tachado. Se omite un descuento si ya existe uno con el mismo nombre,
        para no duplicarlo si el comando se ejecuta de nuevo.
        """
        dados_de_baja = list(Producto.objects.filter(baja=True).order_by("pk"))
        creados = 0
        for indice, (nombre, porcentaje, d_ini, m_ini, d_fin, m_fin, activo) in enumerate(CATALOGO):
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
            if indice == 0 and dados_de_baja:
                descuento.productos.add(dados_de_baja[0])
            creados += 1
        return creados

    def _crear_expiracion(self):
        """
        Crea un descuento por expiración para la mitad de los productos
        expirables (siempre los mismos), con sus lotes fechados a partir de hoy.
        Se omiten los que ya tienen uno, para no duplicarlo si el comando se
        ejecuta de nuevo. Se reparten tres situaciones para revisar las
        pantallas: con un lote dentro de la anticipación (activo), con todos los
        lotes lejos (inactivo) y con unidades que todavía no se cargaron en lotes.
        """
        hoy = timezone.localdate()
        expirables = ProductoEmpaquetado.objects.filter(es_expirable=True, baja=False).order_by(
            "pk"
        )
        creados = 0
        for indice, producto in enumerate(list(expirables)[::2]):
            dias = random.choice([5, 7, 10])  # nosec B311
            porcentaje = random.choice([10, 15, 20, 25])  # nosec B311
            if DescPorExpiracion.objects.filter(producto=producto, baja=False).exists():
                continue
            descuento = DescPorExpiracion.crear(
                f"Vencimiento {producto.nombre}"[:50], porcentaje, dias, producto
            )
            creados += 1
            stock = int(producto.cant_stock)
            if not stock:
                continue
            # Hasta tres lotes que suman el stock: el primero vence dentro de la
            # anticipación solo en la primera situación.
            partes = [
                parte for parte in (stock // 3, stock // 3, stock - 2 * (stock // 3)) if parte
            ]
            primero = dias - 1 if indice % 3 == 0 else dias + 20
            lotes = [
                (Decimal(parte), hoy + timedelta(days=primero + 30 * numero))
                for numero, parte in enumerate(partes)
            ]
            descuento.asociar_lotes(lotes)
            if indice % 3 == 2:
                # Se quita el último lote, como si esas unidades hubieran entrado
                # después: quedan por cargar, sin tocar el inventario.
                descuento.lotes.order_by("-fecha_expiracion").first().delete()
        return creados
