"""
Comando para poblar el inventario con productos de prueba.

Uso:
    python manage.py poblar_inventario
    python manage.py poblar_inventario --cantidad 80
    python manage.py poblar_inventario --limpiar

Genera categorías (con subcategorías), marcas, modelos y tamaños de ejemplo, y
a partir de ellos productos empaquetados, dados de alta con la misma operación
que la pantalla (ProductoEmpaquetado.crear). Los fraccionables generan además
su producto fraccionado, con stock cero: no hay unidades sueltas hasta que
alguien fracciona un paquete.

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.descuentos.models import Descuento
from apps.inventario.models import (
    Categoria,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)

UNIDADES = Producto.TipoMedicion.UNIDADES
PESO = Producto.TipoMedicion.PESO

# ----------------------------------------------------------------------------
# Catálogo de productos de ejemplo
#
# Cada entrada define: (nombre base, ruta de la categoría, prefijo de código,
# tamaños posibles, si es fraccionable, tipo de medición, si expira).
#
# La ruta va de la categoría raíz a la subcategoría más profunda (hasta tres
# niveles), para que el filtro en cascada de la pantalla tenga con qué probarse.
#
# Vencen los productos para los que tiene sentido: las pinturas, el diluyente
# y los aglomerantes (cemento y cal). Sus descuentos por expiración los carga el
# comando poblar_descuentos.
# ----------------------------------------------------------------------------
MANUALES = ("Herramientas", "Manuales")
CATALOGO = [
    ("Martillo carpintero", MANUALES, "HRM", ["300 g", "500 g", "800 g"], False, UNIDADES, False),
    (
        "Destornillador Phillips",
        (*MANUALES, "Destornilladores"),
        "HRM",
        ["PH0", "PH1", "PH2", "PH3"],
        False,
        UNIDADES,
        False,
    ),
    (
        "Destornillador plano",
        (*MANUALES, "Destornilladores"),
        "HRM",
        ["3 mm", "5 mm", "8 mm"],
        False,
        UNIDADES,
        False,
    ),
    ("Pinza universal", MANUALES, "HRM", ['6"', '7"', '8"'], False, UNIDADES, False),
    ("Llave ajustable", MANUALES, "HRM", ['6"', '10"', '12"'], False, UNIDADES, False),
    ("Serrucho de mano", MANUALES, "HRM", ['16"', '20"', '22"'], False, UNIDADES, False),
    (
        "Cinta metrica",
        ("Herramientas", "Medicion"),
        "HRM",
        ["3 m", "5 m", "8 m"],
        False,
        UNIDADES,
        False,
    ),
    (
        "Nivel de burbuja",
        ("Herramientas", "Medicion"),
        "HRM",
        ["30 cm", "60 cm", "100 cm"],
        False,
        UNIDADES,
        False,
    ),
    ("Alicate de corte", MANUALES, "HRM", ['5"', '7"'], False, UNIDADES, False),
    ("Juego de llaves Allen", MANUALES, "HRM", ["9 piezas", "13 piezas"], False, UNIDADES, False),
    (
        "Caja de tornillos",
        ("Fijaciones", "Tornillos"),
        "FIJ",
        ["4x25 mm", "6x40 mm", "8x60 mm"],
        True,
        UNIDADES,
        False,
    ),
    ("Caja de clavos", ("Fijaciones", "Clavos"), "FIJ", ['1"', '2"', '3"'], True, PESO, False),
    (
        "Tarugos plasticos",
        ("Fijaciones", "Tornillos"),
        "FIJ",
        ["6 mm", "8 mm", "10 mm"],
        True,
        UNIDADES,
        False,
    ),
    (
        "Tuercas hexagonales",
        ("Fijaciones", "Tuercas y arandelas"),
        "FIJ",
        ["M6", "M8", "M10"],
        True,
        UNIDADES,
        False,
    ),
    (
        "Arandelas planas",
        ("Fijaciones", "Tuercas y arandelas"),
        "FIJ",
        ["M6", "M8", "M10"],
        True,
        UNIDADES,
        False,
    ),
    ("Remaches pop", ("Fijaciones",), "FIJ", ["3.2 mm", "4.0 mm", "4.8 mm"], True, UNIDADES, False),
    (
        "Latex interior",
        ("Pinturas", "Latex y esmaltes"),
        "PIN",
        ["1 L", "4 L", "10 L", "20 L"],
        False,
        UNIDADES,
        True,
    ),
    (
        "Esmalte sintetico",
        ("Pinturas", "Latex y esmaltes"),
        "PIN",
        ["0.5 L", "1 L", "4 L"],
        False,
        UNIDADES,
        True,
    ),
    (
        "Barniz marino",
        ("Pinturas", "Latex y esmaltes"),
        "PIN",
        ["1 L", "4 L"],
        False,
        UNIDADES,
        True,
    ),
    ("Diluyente", ("Pinturas",), "PIN", ["1 L", "5 L"], False, UNIDADES, True),
    (
        "Rodillo de pintura",
        ("Pinturas", "Accesorios"),
        "PIN",
        ["10 cm", "22 cm"],
        False,
        UNIDADES,
        False,
    ),
    (
        "Pincel de cerda",
        ("Pinturas", "Accesorios"),
        "PIN",
        ['1"', '2"', '3"'],
        False,
        UNIDADES,
        False,
    ),
    (
        "Cable unipolar",
        ("Electricidad",),
        "ELE",
        ["1.5 mm2", "2.5 mm2", "4 mm2"],
        True,
        PESO,
        False,
    ),
    ("Llave termica", ("Electricidad",), "ELE", ["10 A", "16 A", "25 A"], False, UNIDADES, False),
    ("Tomacorriente doble", ("Electricidad",), "ELE", ["Estandar"], False, UNIDADES, False),
    ("Lampara LED", ("Electricidad",), "ELE", ["7 W", "12 W", "20 W"], False, UNIDADES, False),
    ("Cinta aisladora", ("Electricidad",), "ELE", ["10 m", "20 m"], False, UNIDADES, False),
    ("Cano PVC", ("Plomeria",), "PLO", ["20 mm", "40 mm", "63 mm"], False, UNIDADES, False),
    ("Codo PVC 90 grados", ("Plomeria",), "PLO", ["20 mm", "40 mm"], True, UNIDADES, False),
    ("Canilla de bronce", ("Plomeria",), "PLO", ['1/2"', '3/4"'], False, UNIDADES, False),
    ("Teflon en cinta", ("Plomeria",), "PLO", ["10 m", "20 m"], True, UNIDADES, False),
    ("Sifon flexible", ("Plomeria",), "PLO", ["Estandar"], False, UNIDADES, False),
    ("Bolsa de cemento", ("Construccion",), "CON", ["25 kg", "50 kg"], False, PESO, True),
    ("Bolsa de cal", ("Construccion",), "CON", ["25 kg"], False, PESO, True),
    ("Malla de alambre", ("Construccion",), "CON", ["1 m", "2 m"], False, UNIDADES, False),
    ("Ladrillo hueco", ("Construccion",), "CON", ["8 cm", "12 cm", "18 cm"], True, UNIDADES, False),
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
            help="Elimina todos los productos y su taxonomía antes de cargar.",
        )

    # La transacción atómica garantiza que la carga se complete entera o no se
    # aplique nada. Si falla a mitad de camino, la base queda como estaba y no
    # con la mitad de los productos cargados.
    @transaction.atomic
    def handle(self, *args, **opciones):
        cantidad = opciones["cantidad"]

        if opciones["limpiar"]:
            self._limpiar()

        # Semilla fija: garantiza que dos ejecuciones generen exactamente los
        # mismos datos. Sin esto, cada corrida daría precios y stocks distintos,
        # lo que dificulta reproducir un problema encontrado en pantalla.
        random.seed(42)

        categorias = self._crear_categorias()
        marcas = self._crear_marcas()

        self.stdout.write(f"Categorías disponibles: {len(categorias)}")
        self.stdout.write(f"Marcas disponibles: {len(marcas)}")

        creados_e, creados_f = self._crear_productos(categorias, marcas, cantidad)
        self._dar_de_baja_algunos()

        self._mostrar_resumen(creados_e, creados_f)

    def _limpiar(self):
        """
        Borra todos los productos junto con la taxonomía que este comando
        gestiona (categorías, marcas, modelos y tamaños).

        El orden importa: hay que borrar primero los productos, porque las
        tablas de taxonomía usan on_delete=PROTECT, y Django se niega a
        borrar una fila mientras algo la siga referenciando. Dentro de los
        productos, primero van los fraccionados: cada uno depende de un
        empaquetado con la misma protección. Las categorías se borran de la
        más profunda a la raíz, porque cada subcategoría protege a su padre.
        """
        # Los descuentos dependen de los productos (el por expiración los
        # protege): se borran antes, con sus lotes.
        borrados_d = Descuento.objects.count()
        Descuento.objects.all().delete()
        borrados_f, _ = ProductoFraccionado.objects.all().delete()
        borrados_e, _ = ProductoEmpaquetado.objects.all().delete()
        borradas_c = 0
        while Categoria.objects.exists():
            borradas, _ = Categoria.objects.filter(subcategorias__isnull=True).delete()
            borradas_c += borradas
        borradas_m, _ = Marca.objects.all().delete()
        borrados_mo, _ = Modelo.objects.all().delete()
        borrados_t, _ = Tamano.objects.all().delete()

        self.stdout.write(
            self.style.WARNING(
                f"Eliminados {borrados_d} descuentos, {borrados_e} empaquetados, "
                f"{borrados_f} fraccionados, "
                f"{borradas_c} categorías, {borradas_m} marcas, {borrados_mo} modelos "
                f"y {borrados_t} tamaños."
            )
        )

    def _crear_categorias(self):
        """
        Crea (o recupera) las categorías y subcategorías que aparecen en el
        catálogo, indexadas por su ruta.

        Se guardan en un diccionario para que el bucle de productos las
        asigne por referencia sin consultar la base en cada iteración.
        get_or_create evita duplicarlas si el comando se ejecuta más de una
        vez sin la opción --limpiar.
        """
        categorias = {}
        for entrada in CATALOGO:
            ruta = entrada[1]
            padre = None
            for nivel in range(1, len(ruta) + 1):
                tramo = ruta[:nivel]
                if tramo not in categorias:
                    categorias[tramo], _ = Categoria.objects.get_or_create(
                        nombre=tramo[-1], padre=padre, baja=False
                    )
                padre = categorias[tramo]

        return categorias

    def _crear_marcas(self):
        """Crea (o recupera) las marcas de ejemplo, indexadas por nombre."""
        marcas = {}
        for nombre in MARCAS:
            marcas[nombre], _ = Marca.objects.get_or_create(nombre=nombre, baja=False)

        return marcas

    def _crear_productos(self, categorias, marcas, cantidad):
        """
        Genera los productos empaquetados y, para los fraccionables, sus
        fraccionados (los crea la misma operación del alta).

        Se arma primero la lista completa de combinaciones posibles
        (producto base x tamaño) y después se recorre en orden aleatorio,
        para no repetir productos idénticos si la cantidad pedida es menor
        al total disponible.
        """
        combinaciones = []
        for base, ruta, prefijo, tamanos, fraccionable, tipo_medicion, expira in CATALOGO:
            for tamano in tamanos:
                combinaciones.append(
                    (base, ruta, prefijo, tamano, fraccionable, tipo_medicion, expira)
                )

        random.shuffle(combinaciones)

        creados_e = 0
        creados_f = 0

        for indice, datos in enumerate(combinaciones[:cantidad], start=1):
            base, ruta, prefijo, tamano_nombre, fraccionable, tipo_medicion, expira = datos

            # Los códigos solo admiten letras mayúsculas y números.
            codigo = f"{prefijo}{indice:04d}"

            # Se omite el producto si ya existe, para que el comando pueda
            # ejecutarse varias veces sin romper la restricción de unicidad.
            if Producto.objects.filter(cod_producto=codigo).exists():
                continue

            tamano, _ = Tamano.objects.get_or_create(nombre=tamano_nombre, baja=False)

            # Un puñado de modelos por prefijo, en vez de uno distinto por
            # producto: así varios productos de la misma familia pueden
            # compartir modelo, como pasaría con mercadería real.
            modelo_nombre = f"{prefijo}-{random.randint(1, 5)}"  # nosec B311
            modelo, _ = Modelo.objects.get_or_create(nombre=modelo_nombre, baja=False)

            marca = marcas[random.choice(MARCAS)]  # nosec B311
            nombre = f"{base} {tamano_nombre}"

            precio_compra = Decimal(random.randrange(800, 45000, 50))  # nosec B311

            if tipo_medicion == PESO:
                cant_paquete = Decimal(random.choice(["1", "5", "12.5", "25"]))  # nosec B311
            elif fraccionable:
                cant_paquete = Decimal(random.choice([25, 50, 100, 250]))  # nosec B311
            else:
                cant_paquete = Decimal(1)

            umbral = random.choice([10, 20, 30, 40])  # nosec B311
            reposicion = random.choice([20, 50, 100])  # nosec B311

            # Distribución deliberada del stock para que la pantalla muestre los
            # tres estados. Con valores puramente aleatorios podría no aparecer
            # ningún caso de alerta.
            sorteo = random.random()  # nosec B311
            if sorteo < 0.10:
                stock = 0  # Sin stock
            elif sorteo < 0.30:
                stock = random.randint(1, umbral - 1)  # nosec B311 # Stock bajo
            else:
                stock = random.randint(umbral, umbral + 80)  # nosec B311 # Stock ideal

            # El estado de stock y el precio de venta no se asignan: los calcula
            # el modelo al guardar.
            ProductoEmpaquetado.crear(
                nombre=nombre,
                cod_producto=codigo,
                marca=marca,
                modelo=modelo,
                categoria=categorias[ruta],
                tamano=tamano,
                tipo_medicion=tipo_medicion,
                cant_paquete=cant_paquete,
                es_fraccionable=fraccionable,
                es_expirable=expira,
                precio_compra=precio_compra,
                cant_stock=Decimal(stock),
                umbral_minimo=umbral,
                cant_reposicion=reposicion,
                cod_fraccionable=f"{codigo}F" if fraccionable else None,
            )
            creados_e += 1
            if fraccionable:
                creados_f += 1

        return creados_e, creados_f

    def _dar_de_baja_algunos(self):
        """
        Deja tres productos dados de baja, para revisar cómo se muestran (por
        ejemplo, tachados en la consulta de un descuento por plazo). Se marcan
        directamente en la base: la baja del sistema todavía no funciona, porque
        consulta a módulos que no existen (pedidos, proveedores, reservas). Se
        eligen no fraccionables ni expirables, que no arrastran a otro producto
        ni a un descuento.
        """
        candidatos = list(
            ProductoEmpaquetado.objects.filter(
                es_fraccionable=False, es_expirable=False, baja=False
            ).order_by("pk")
        )
        if Producto.objects.filter(baja=True).exists() or len(candidatos) < 3:
            return
        elegidos = random.sample(candidatos, 3)  # nosec B311
        Producto.objects.filter(pk__in=[p.pk for p in elegidos]).update(baja=True)

    def _mostrar_resumen(self, creados_e, creados_f):
        self.stdout.write(
            self.style.SUCCESS(f"Se crearon {creados_e} empaquetados y {creados_f} fraccionados.")
        )
        self.stdout.write(
            f"Total en inventario: "
            f"{ProductoEmpaquetado.objects.count()} empaquetados, "
            f"{ProductoFraccionado.objects.count()} fraccionados, "
            f"{Categoria.objects.count()} categorías, "
            f"{Marca.objects.count()} marcas, "
            f"{Modelo.objects.count()} modelos, "
            f"{Tamano.objects.count()} tamaños."
        )

        # Conteo por estado, útil para confirmar que la carga cubrió los tres
        # casos y que el cálculo automático funcionó. Solo se cuenta sobre los
        # empaquetados: el fraccionado no tiene umbral mínimo.
        self.stdout.write("Estados de stock (empaquetados):")
        for valor, etiqueta in Producto.EstadoStock.choices:
            conteo = ProductoEmpaquetado.objects.filter(estado_stock=valor).count()
            self.stdout.write(f"  {etiqueta}: {conteo}")
