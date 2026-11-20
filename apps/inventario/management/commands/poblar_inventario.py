"""
Comando para poblar el inventario con los artículos de ejemplo.

Uso:
    python manage.py poblar_inventario
    python manage.py poblar_inventario --cantidad 150
    python manage.py poblar_inventario --limpiar

Carga los artículos del catálogo articulos_ferreteria.md (1000 artículos de
ferretería), en su orden, como productos empaquetados dados de alta con la
misma operación que la pantalla (ProductoEmpaquetado.crear). De cada artículo
toma el nombre, el precio de compra, si es fraccionable, la cantidad por
paquete, el tipo de medición, si es expirable, la categoría, el modelo, el
tamaño y la marca. El código es el del catálogo sin el guion (el sistema solo
admite letras mayúsculas y números) y el fraccionado lleva el mismo código con
una F al final; nace con stock cero.

El catálogo no trae el stock, el umbral mínimo ni la cantidad de reposición:
se eligen al azar, con una semilla fija. Los expirables con stock se cargan
con sus lotes, con la misma operación que la ventana de los lotes
(cargar_lotes): todos con todas sus unidades, salvo uno, que queda con unidades
por cargar para ver el aviso de las pantallas.

Los datos son ficticios y solo sirven para desarrollo: no deben cargarse en el
entorno del negocio.
"""

import random
import re
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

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
from apps.pedidos.models import ItemPedido, Pedido
from apps.proveedores.models import (
    ArchivoExcel,
    CatalogoPrecios,
    Consulta,
    ItemCatalogoPrecios,
    ItemConsulta,
    Proveedor,
    RespuestaProveedor,
)

# El catálogo está en la carpeta management de inventario, junto a este comando.
CATALOGO = Path(__file__).resolve().parent.parent / "articulos_ferreteria.md"

# El tipo de medición del catálogo, como lo guarda el sistema.
TIPOS_DE_MEDICION = {
    "Unidades": Producto.TipoMedicion.UNIDADES,
    "Peso (kg)": Producto.TipoMedicion.PESO,
}


def leer_catalogo():
    """
    Los artículos del catálogo, en su orden: una fila de su tabla por artículo
    (las que empiezan con un código como TOR-0063), como diccionarios.
    """
    articulos = []
    for linea in CATALOGO.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\| [A-Z]{3}-\d", linea):
            continue
        (
            codigo,
            nombre,
            precio,
            fraccionable,
            cantidad,
            medicion,
            expirable,
            categoria,
            modelo,
            tamano,
            marca,
        ) = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        articulos.append(
            {
                "codigo": codigo.replace("-", ""),
                "nombre": nombre,
                # "$ 19.010,00": el punto separa los miles y la coma, los decimales.
                "precio": Decimal(precio.replace("$", "").replace(".", "").replace(",", ".")),
                "fraccionable": fraccionable == "Sí",
                # "25 u." o "5 kg": el número, sin la abreviatura.
                "cantidad": Decimal(cantidad.split()[0]),
                "medicion": TIPOS_DE_MEDICION[medicion],
                "expirable": expirable == "Sí",
                "categoria": categoria,
                "modelo": modelo,
                "tamano": tamano,
                "marca": marca,
            }
        )
    return articulos


class Command(BaseCommand):
    help = "Carga en el inventario los artículos de ejemplo de articulos_ferreteria.md."

    def add_arguments(self, parser):
        parser.add_argument(
            "--cantidad",
            type=int,
            default=None,
            help="Carga solo los primeros N artículos del catálogo (por defecto: todos).",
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
        if opciones["limpiar"]:
            self._limpiar()

        # Semilla fija: garantiza que dos ejecuciones generen exactamente los
        # mismos stocks. Sin esto, cada corrida daría valores distintos, lo que
        # dificulta reproducir un problema encontrado en pantalla.
        random.seed(42)

        articulos = leer_catalogo()[: opciones["cantidad"]]
        creados_e, creados_f = self._crear_productos(articulos)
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
        # Lo de proveedores se borra antes que los productos, porque los
        # productos consultados están protegidos; y de lo que depende a lo que
        # protege: los productos de cada respuesta, las respuestas, las
        # consultas, las filas de los catálogos, los catálogos, los archivos y
        # los proveedores. Los archivos se borran del disco recién cuando
        # termina bien la limpieza: si algo falla, la base vuelve atrás y los
        # archivos siguen estando.
        # Los pedidos protegen a sus proveedores, sus consultas y sus
        # productos: se borran primero, con sus productos.
        ItemPedido.objects.all().delete()
        borrados_pe, _ = Pedido.objects.all().delete()
        rutas = [archivo.archivo.name for archivo in ArchivoExcel.objects.all()]
        ItemConsulta.objects.all().delete()
        RespuestaProveedor.objects.all().delete()
        Consulta.objects.all().delete()
        ItemCatalogoPrecios.objects.all().delete()
        CatalogoPrecios.objects.all().delete()
        ArchivoExcel.objects.all().delete()
        borrados_p, _ = Proveedor.objects.all().delete()
        almacen = ArchivoExcel._meta.get_field("archivo").storage
        transaction.on_commit(lambda: [almacen.delete(ruta) for ruta in rutas])

        # Los descuentos dependen de los productos (el por expiración los
        # protege): se borran antes. Los lotes se borran con su producto.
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
                f"Eliminados {borrados_pe} pedidos, {borrados_p} proveedores, "
                f"{borrados_d} descuentos, "
                f"{borrados_e} empaquetados, "
                f"{borrados_f} fraccionados, "
                f"{borradas_c} categorías, {borradas_m} marcas, {borrados_mo} modelos "
                f"y {borrados_t} tamaños."
            )
        )

    def _clasificacion(self, modelo, nombre, guardadas):
        """
        La categoría, la marca, el modelo o el tamaño con ese nombre: la que ya
        existe (sin distinguir mayúsculas, como la unicidad de la base) o una
        nueva. Se recuerdan en `guardadas` para no consultar la base por cada
        artículo.
        """
        clave = (modelo, nombre.lower())
        if clave not in guardadas:
            existente = modelo.objects.filter(nombre__iexact=nombre).first()
            guardadas[clave] = existente or modelo.objects.create(nombre=nombre)
        return guardadas[clave]

    def _crear_productos(self, articulos):
        """
        Da de alta cada artículo como empaquetado y, si es fraccionable, su
        fraccionado (los crea la misma operación del alta). Se omite el que ya
        existe, para que el comando pueda ejecutarse varias veces.
        """
        guardadas = {}
        creados_e = 0
        creados_f = 0
        # Si ya quedó el producto con unidades por cargar (uno solo).
        falta_uno = False

        for articulo in articulos:
            # El sorteo se hace siempre, aunque el artículo ya exista: así cada
            # artículo recibe los mismos valores en todas las ejecuciones.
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

            codigo = articulo["codigo"]
            if Producto.objects.filter(cod_producto=codigo).exists():
                continue

            # El estado de stock y el precio de venta no se asignan: los calcula
            # el modelo al guardar.
            paquete = ProductoEmpaquetado.crear(
                nombre=articulo["nombre"],
                cod_producto=codigo,
                marca=self._clasificacion(Marca, articulo["marca"], guardadas),
                modelo=self._clasificacion(Modelo, articulo["modelo"], guardadas),
                categoria=self._clasificacion(Categoria, articulo["categoria"], guardadas),
                tamano=self._clasificacion(Tamano, articulo["tamano"], guardadas),
                tipo_medicion=articulo["medicion"],
                cant_paquete=articulo["cantidad"],
                es_fraccionable=articulo["fraccionable"],
                es_expirable=articulo["expirable"],
                precio_compra=articulo["precio"],
                cant_stock=Decimal(stock),
                umbral_minimo=umbral,
                cant_reposicion=reposicion,
                cod_fraccionable=f"{codigo}F" if articulo["fraccionable"] else None,
            )
            creados_e += 1
            if articulo["fraccionable"]:
                creados_f += 1
            if articulo["expirable"] and stock:
                quitado = self._cargar_lotes(paquete, stock, quitar_el_ultimo=not falta_uno)
                falta_uno = falta_uno or quitado

        return creados_e, creados_f

    def _cargar_lotes(self, paquete, stock, quitar_el_ultimo):
        """
        Carga el stock del expirable en hasta tres lotes, fechados desde dentro de
        diez días, cada uno treinta días después del anterior. Con
        quitar_el_ultimo se borra el último lote (si hay más de uno), como si
        esas unidades hubieran entrado después: quedan por cargar, para revisar
        el aviso de las pantallas. Devuelve si se borró.
        """
        hoy = timezone.localdate()
        partes = [parte for parte in (stock // 3, stock // 3, stock - 2 * (stock // 3)) if parte]
        paquete.cargar_lotes(
            [
                (Decimal(parte), hoy + timedelta(days=10 + 30 * numero))
                for numero, parte in enumerate(partes)
            ]
        )
        if quitar_el_ultimo and len(partes) > 1:
            paquete.lotes.order_by("-fecha_expiracion").first().delete()
            return True
        return False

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
