"""
Comando para poblar el inventario con productos de prueba.

Uso:
    python manage.py poblar_inventario
    python manage.py poblar_inventario --cantidad 80
    python manage.py poblar_inventario --limpiar

Genera productos empaquetados y, a partir de los que son fraccionables, sus
productos fraccionados correspondientes. Estos ultimos nacen con stock cero:
no hay unidades sueltas hasta que alguien abra un paquete (CU-10).

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.inventario.models import (
    CategoriaProducto,
    ProductoEmpaquetado,
    ProductoFraccionado,
)

# ----------------------------------------------------------------------------
# Catálogo de productos de ejemplo
#
# Cada entrada define: (nombre base, categoría, prefijo de código, tamaños
# posibles, si es fraccionable, unidad de medición)
# ----------------------------------------------------------------------------
CATALOGO = [
    # (nombre base, categoría, prefijo, tamaños, fraccionable, medición, expira)
    (
        "Martillo carpintero",
        "Herramientas",
        "HRM",
        ["300 g", "500 g", "800 g"],
        False,
        "unidades",
        False,
    ),
    (
        "Destornillador Phillips",
        "Herramientas",
        "HRM",
        ["PH0", "PH1", "PH2", "PH3"],
        False,
        "unidades",
        False,
    ),
    (
        "Destornillador plano",
        "Herramientas",
        "HRM",
        ["3 mm", "5 mm", "8 mm"],
        False,
        "unidades",
        False,
    ),
    ("Pinza universal", "Herramientas", "HRM", ['6"', '7"', '8"'], False, "unidades", False),
    ("Llave ajustable", "Herramientas", "HRM", ['6"', '10"', '12"'], False, "unidades", False),
    ("Serrucho de mano", "Herramientas", "HRM", ['16"', '20"', '22"'], False, "unidades", False),
    ("Cinta metrica", "Herramientas", "HRM", ["3 m", "5 m", "8 m"], False, "unidades", False),
    (
        "Nivel de burbuja",
        "Herramientas",
        "HRM",
        ["30 cm", "60 cm", "100 cm"],
        False,
        "unidades",
        False,
    ),
    ("Alicate de corte", "Herramientas", "HRM", ['5"', '7"'], False, "unidades", False),
    (
        "Juego de llaves Allen",
        "Herramientas",
        "HRM",
        ["9 piezas", "13 piezas"],
        False,
        "unidades",
        False,
    ),
    (
        "Caja de tornillos",
        "Fijaciones",
        "FIJ",
        ["4x25 mm", "6x40 mm", "8x60 mm"],
        True,
        "unidades",
        False,
    ),
    ("Caja de clavos", "Fijaciones", "FIJ", ['1"', '2"', '3"'], True, "peso", False),
    ("Tarugos plasticos", "Fijaciones", "FIJ", ["6 mm", "8 mm", "10 mm"], True, "unidades", False),
    ("Tuercas hexagonales", "Fijaciones", "FIJ", ["M6", "M8", "M10"], True, "unidades", False),
    ("Arandelas planas", "Fijaciones", "FIJ", ["M6", "M8", "M10"], True, "unidades", False),
    ("Remaches pop", "Fijaciones", "FIJ", ["3.2 mm", "4.0 mm", "4.8 mm"], True, "unidades", False),
    # Las pinturas y solventes tienen vida útil: se secan, se separan o pierden
    # propiedades con el tiempo.
    ("Latex interior", "Pinturas", "PIN", ["1 L", "4 L", "10 L", "20 L"], False, "unidades", True),
    ("Esmalte sintetico", "Pinturas", "PIN", ["0.5 L", "1 L", "4 L"], False, "unidades", True),
    ("Barniz marino", "Pinturas", "PIN", ["1 L", "4 L"], False, "unidades", True),
    ("Diluyente", "Pinturas", "PIN", ["1 L", "5 L"], False, "unidades", True),
    ("Rodillo de pintura", "Pinturas", "PIN", ["10 cm", "22 cm"], False, "unidades", False),
    ("Pincel de cerda", "Pinturas", "PIN", ['1"', '2"', '3"'], False, "unidades", False),
    ("Cable unipolar", "Electricidad", "ELE", ["1.5 mm2", "2.5 mm2", "4 mm2"], True, "peso", False),
    ("Llave termica", "Electricidad", "ELE", ["10 A", "16 A", "25 A"], False, "unidades", False),
    ("Tomacorriente doble", "Electricidad", "ELE", ["Estandar"], False, "unidades", False),
    ("Lampara LED", "Electricidad", "ELE", ["7 W", "12 W", "20 W"], False, "unidades", False),
    ("Cinta aisladora", "Electricidad", "ELE", ["10 m", "20 m"], False, "unidades", False),
    ("Cano PVC", "Plomeria", "PLO", ["20 mm", "40 mm", "63 mm"], False, "unidades", False),
    ("Codo PVC 90 grados", "Plomeria", "PLO", ["20 mm", "40 mm"], True, "unidades", False),
    ("Canilla de bronce", "Plomeria", "PLO", ['1/2"', '3/4"'], False, "unidades", False),
    ("Teflon en cinta", "Plomeria", "PLO", ["10 m", "20 m"], True, "unidades", False),
    ("Sifon flexible", "Plomeria", "PLO", ["Estandar"], False, "unidades", False),
    # Los aglomerantes fraguan con la humedad ambiente y tienen fecha límite.
    ("Bolsa de cemento", "Construccion", "CON", ["25 kg", "50 kg"], False, "peso", True),
    ("Bolsa de cal", "Construccion", "CON", ["25 kg"], False, "peso", True),
    ("Malla de alambre", "Construccion", "CON", ["1 m", "2 m"], False, "unidades", False),
    ("Ladrillo hueco", "Construccion", "CON", ["8 cm", "12 cm", "18 cm"], True, "unidades", False),
]

MARCAS = ["Stanley", "Bahco", "Tramontina", "Black+Decker", "Sika", "Alba", "Generica"]


class Command(BaseCommand):
    help = "Carga productos empaquetados y fraccionados de prueba en el inventario."

    def add_arguments(self, parser):
        parser.add_argument(
            "--cantidad",
            type=int,
            default=50,
            help="Cantidad de productos empaquetados a generar (por defecto: 50).",
        )
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Elimina todos los productos existentes antes de cargar.",
        )

    # La transacción atómica garantiza que la carga se complete entera o no se
    # aplique nada. Si falla a mitad de camino, la base queda como estaba y no
    # con la mitad de los productos cargados.
    @transaction.atomic
    def handle(self, *args, **opciones):
        cantidad = opciones["cantidad"]

        if opciones["limpiar"]:
            # El orden importa: los fraccionados dependen de los empaquetados
            # con on_delete=PROTECT, y los empaquetados de las categorías por lo
            # mismo. Borrar de atrás hacia adelante evita errores de integridad.
            borrados_f, _ = ProductoFraccionado.objects.all().delete()
            borrados_e, _ = ProductoEmpaquetado.objects.all().delete()
            borradas_c, _ = CategoriaProducto.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(
                    f"Eliminados {borrados_e} empaquetados, "
                    f"{borrados_f} fraccionados y {borradas_c} categorías."
                )
            )

        # Semilla fija: garantiza que dos ejecuciones generen exactamente los
        # mismos datos. Sin esto, cada corrida daría precios y stocks distintos,
        # lo que dificulta reproducir un problema encontrado en pantalla.
        random.seed(42)

        # Las categorías pasan a ser registros propios de la tabla
        # CategoriaProducto. Se crean todas primero y se guardan en un
        # diccionario, de modo que el bucle de productos las asigne por
        # referencia sin consultar la base en cada iteración.
        #
        # get_or_create evita duplicarlas si el comando se ejecuta más de una
        # vez sin la opción --limpiar.
        categorias = {}
        for entrada in CATALOGO:
            nombre_categoria = entrada[1]
            if nombre_categoria not in categorias:
                categorias[nombre_categoria], _ = CategoriaProducto.objects.get_or_create(
                    nombre=nombre_categoria
                )

        self.stdout.write(f"Categorías disponibles: {len(categorias)}")

        # Se arma primero la lista completa de combinaciones posibles
        # (producto x tamaño) y después se recorre, para no repetir productos
        # idénticos si la cantidad pedida es menor al total disponible.
        combinaciones = []
        for base, categoria, prefijo, tamanos, fraccionable, medicion, expira in CATALOGO:
            for tamano in tamanos:
                combinaciones.append(
                    (base, categoria, prefijo, tamano, fraccionable, medicion, expira)
                )

        random.shuffle(combinaciones)

        creados_e = 0
        creados_f = 0

        for indice, datos in enumerate(combinaciones[:cantidad], start=1):
            base, categoria, prefijo, tamano, fraccionable, medicion, expira = datos

            codigo = f"{prefijo}-{indice:04d}"

            # Se omite el producto si ya existe, para que el comando pueda
            # ejecutarse varias veces sin romper la restricción de unicidad.
            if ProductoEmpaquetado.objects.filter(codigo=codigo).exists():
                continue

            precio_compra = Decimal(random.randrange(800, 45000, 50))  # nosec B311

            if medicion == "peso":
                cantidad_paquete = Decimal(random.choice([1, 5, 10, 25]))  # nosec B311
            elif fraccionable:
                cantidad_paquete = Decimal(random.choice([25, 50, 100, 250]))  # nosec B311
            else:
                cantidad_paquete = Decimal(1)

            marca = random.choice(MARCAS)  # nosec B311
            modelo = random.choice(["", "", f"{prefijo}-{random.randint(100, 999)}"])  # nosec B311
            nombre = f"{base} {tamano}"  # nosec B311
            umbral = random.choice([10, 20, 30, 40])  # nosec B311

            # Distribución deliberada del stock para que la pantalla muestre los
            # tres estados. Con valores puramente aleatorios podría no aparecer
            # ningún caso de alerta.
            sorteo = random.random()  # nosec B311
            if sorteo < 0.10:
                stock = 0  # sin_stock
            elif sorteo < 0.30:
                stock = random.randint(1, umbral)  # nosec B311 # bajo_stock
            else:
                stock = random.randint(umbral + 1, umbral + 80)  # nosec B311 # stock_ideal

            # No se asigna el campo "estado": lo calcula solo el save() del
            # modelo a partir del stock y el umbral.
            empaquetado = ProductoEmpaquetado.objects.create(
                codigo=codigo,
                nombre=nombre,
                marca=marca,
                modelo=modelo,
                categoria=categorias[categoria],
                tamano=tamano,
                precio_compra=precio_compra,
                es_fraccionable=fraccionable,
                medicion=medicion,
                cantidad_por_paquete=cantidad_paquete,
                cantidad_stock=stock,
                umbral_minimo=umbral,
                es_expirable=expira,
            )
            creados_e += 1

            # ---- Fraccionado derivado ----
            #
            # Ya no se construye a mano: lo crea el propio modelo a partir del
            # paquete. El nombre se compone de él, los atributos se copian de él
            # y el stock arranca en cero, porque no hay unidades sueltas hasta
            # que alguien abra un paquete (CU-10).
            #
            # Tampoco tiene umbral mínimo propio: sus unidades se reponen
            # fraccionando y no pidiéndolas al proveedor.
            if not fraccionable:
                continue

            codigo_f = f"{codigo}-F"

            if ProductoFraccionado.objects.filter(codigo=codigo_f).exists():
                continue

            ProductoFraccionado.crear_desde_paquete(empaquetado, codigo_f)
            creados_f += 1

        # ---- Resumen ----
        self.stdout.write(
            self.style.SUCCESS(f"Se crearon {creados_e} empaquetados y {creados_f} fraccionados.")
        )
        self.stdout.write(
            f"Total en inventario: "
            f"{ProductoEmpaquetado.objects.count()} empaquetados, "
            f"{ProductoFraccionado.objects.count()} fraccionados, "
            f"{CategoriaProducto.objects.count()} categorías."
        )

        # Conteo por estado, útil para confirmar que la carga cubrió los tres
        # casos y que el cálculo automático funcionó.
        self.stdout.write("Estados de stock:")
        for valor, etiqueta in ProductoEmpaquetado.Estado.choices:
            conteo = (
                ProductoEmpaquetado.objects.filter(estado=valor).count()
                + ProductoFraccionado.objects.filter(estado=valor).count()
            )
            self.stdout.write(f"  {etiqueta}: {conteo}")
