"""
Pruebas de los comandos que cargan datos de ejemplo para el desarrollo —
Gestión Gama.

Pruebas de integración: ejecutan los comandos sobre la base de prueba y
verifican que los datos queden válidos, con los casos que hacen falta para
revisar las pantallas a mano.

Fuentes: RNF-04, RNF-05 y las decisiones del autor D-169, D-213, D-236, D-269,
D-280, D-281, D-757 y D-758. Los productos salen de apps/inventario/management/articulos_ferreteria.md
(D-757): la prueba lee ese archivo por su cuenta para comparar.
"""

import re
from decimal import Decimal
from io import StringIO
from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento
from apps.inventario.models import (
    Categoria,
    Lote,
    Marca,
    Producto,
    ProductoEmpaquetado,
    ProductoFraccionado,
)

# Para no cargar los 1000 artículos en cada prueba (D-757): con 150 hay productos
# de varias categorías, fraccionables y expirables con lotes.
UNA_PARTE = "150"

# El tipo de medición como lo escribe el catálogo y como lo llama el sistema.
MEDICION = {"Unidades": "Unidades", "Peso (kg)": "Peso"}


def ejecutar(comando, *argumentos):
    call_command(comando, *argumentos, stdout=StringIO())


def articulos():
    """Las filas de la tabla del catálogo de artículos, como listas de textos."""
    ruta = (
        Path(settings.BASE_DIR) / "apps" / "inventario" / "management" / "articulos_ferreteria.md"
    )
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\| [A-Z]{3}-\d", linea):
            filas.append([celda.strip() for celda in linea.strip().strip("|").split("|")])
    return filas


def pesos(texto):
    """El precio del archivo ("$ 19.010,00") como número."""
    return Decimal(texto.replace("$", "").replace(".", "").replace(",", ".").strip())


@pytest.fixture
def poblado(db):
    """El inventario (una parte del catálogo) y los descuentos de ejemplo."""
    ejecutar("poblar_inventario", "--cantidad", UNA_PARTE)
    ejecutar("poblar_descuentos")


# ############################################################################
# 22. DATOS DE EJEMPLO — D-280, D-281
# ############################################################################


class TestDatosDeEjemplo:
    def test_poblar_inventario_carga_el_catalogo_de_articulos(self, db):
        """[CP-532]"""
        ejecutar("poblar_inventario")

        filas = articulos()
        assert len(filas) == 1000
        paquetes = {
            p.cod_producto: p
            for p in ProductoEmpaquetado.objects.select_related(
                "categoria", "modelo", "tamano", "marca"
            )
        }
        assert len(paquetes) == 1000
        fraccionables = 0
        for (
            codigo,
            nombre,
            precio,
            fracc,
            cantidad,
            medicion,
            expira,
            cat,
            mod,
            tam,
            marca,
        ) in filas:
            paquete = paquetes[codigo.replace("-", "")]
            assert (
                paquete.nombre,
                paquete.precio_compra,
                paquete.es_fraccionable,
                paquete.cant_paquete,
                paquete.get_tipo_medicion_display(),
                paquete.es_expirable,
                paquete.categoria.nombre,
                paquete.modelo.nombre,
                paquete.tamano.nombre,
                paquete.marca.nombre,
            ) == (
                nombre,
                pesos(precio),
                fracc == "Sí",
                Decimal(cantidad.split()[0]),
                MEDICION[medicion],
                expira == "Sí",
                cat,
                mod,
                tam,
                marca,
            ), codigo
            if fracc == "Sí":
                fraccionables += 1
                assert ProductoFraccionado.objects.filter(
                    cod_producto=codigo.replace("-", "") + "F", producto_origen=paquete
                ).exists(), codigo
        assert fraccionables == 492
        assert ProductoFraccionado.objects.count() == 492
        assert Categoria.objects.count() == 16
        assert not Categoria.objects.filter(padre__isnull=False).exists()
        assert not Producto.objects.filter(baja=True).exists()
        estados = set(ProductoEmpaquetado.objects.values_list("estado_stock", flat=True))
        assert estados == set(Producto.EstadoStock.values)

        ejecutar("poblar_inventario")
        assert (ProductoEmpaquetado.objects.count(), ProductoFraccionado.objects.count()) == (
            1000,
            492,
        )

        # Paso 3: solo los primeros artículos del archivo, en su orden.
        ejecutar("poblar_inventario", "--limpiar", "--cantidad", UNA_PARTE)
        primeros = [fila[0].replace("-", "") for fila in filas[: int(UNA_PARTE)]]
        cargados = ProductoEmpaquetado.objects.order_by("pk").values_list("cod_producto", flat=True)
        assert list(cargados) == primeros

        # Paso 4: una marca que ya existe con otras mayúsculas se usa, no se repite.
        ejecutar("poblar_inventario", "--limpiar", "--cantidad", "0")
        bosch = Marca.objects.create(nombre="bosch")
        ejecutar("poblar_inventario", "--cantidad", UNA_PARTE)
        assert Marca.objects.filter(nombre__iexact="bosch").count() == 1
        de_bosch = {f[0].replace("-", "") for f in filas[: int(UNA_PARTE)] if f[10] == "Bosch"}
        assert de_bosch
        con_bosch = ProductoEmpaquetado.objects.filter(marca=bosch).values_list(
            "cod_producto", flat=True
        )
        assert set(con_bosch) == de_bosch

    def test_poblar_descuentos_por_plazo(self, poblado):
        """[CP-533]"""
        plazos = list(DescPorPlazo.objects.all())

        assert len(plazos) == 15
        for plazo in plazos:
            plazo.full_clean()  # todos válidos
            assert plazo.productos.exists()
        assert any(p.estado_desc == Descuento.EstadoDescuento.INACTIVO for p in plazos)
        # Uno cruza el fin de año.
        assert any(
            (p.mes_inicio, p.dia_inicio) > (p.mes_finalizacion, p.dia_finalizacion) for p in plazos
        )

    def test_poblar_descuentos_por_expiracion(self, db):
        """[CP-534]"""
        ejecutar("poblar_inventario", "--cantidad", UNA_PARTE)
        lotes_antes = sorted(Lote.objects.values_list("pk", "cant_unidades", "fecha_expiracion"))

        ejecutar("poblar_descuentos")

        descuentos = list(DescPorExpiracion.objects.select_related("producto"))
        expirables = Producto.objects.filter(es_expirable=True, baja=False)
        assert len(descuentos) == 15
        assert len(descuentos) + DescPorPlazo.objects.count() == 30
        assert len(descuentos) < expirables.count()  # no todos tienen descuento
        for descuento in descuentos:
            descuento.full_clean()
            assert descuento.producto.es_expirable and not descuento.producto.baja
            assert descuento.producto.lotes.exists()
        estados = {d.estado_desc for d in descuentos}
        assert estados == {Descuento.EstadoDescuento.ACTIVO, Descuento.EstadoDescuento.INACTIVO}
        # poblar_descuentos no crea lotes: los carga poblar_inventario (D-721, D-727).
        lotes = sorted(Lote.objects.values_list("pk", "cant_unidades", "fecha_expiracion"))
        assert lotes == lotes_antes

    def test_repetir_no_duplica_y_limpiar_vuelve_a_cargar(self, poblado):
        """[CP-535]"""
        antes = (DescPorPlazo.objects.count(), DescPorExpiracion.objects.count())
        lotes = sorted(Lote.objects.values_list("pk", "cant_unidades", "fecha_expiracion"))

        ejecutar("poblar_descuentos")
        assert (DescPorPlazo.objects.count(), DescPorExpiracion.objects.count()) == antes

        ejecutar("poblar_descuentos", "--limpiar")
        assert (DescPorPlazo.objects.count(), DescPorExpiracion.objects.count()) == antes
        assert sorted(Lote.objects.values_list("pk", "cant_unidades", "fecha_expiracion")) == lotes

    def test_limpiar_el_inventario_borra_tambien_los_descuentos(self, poblado):
        """[CP-536]"""
        # Los descuentos y los lotes dependen de los productos: limpiar el inventario
        # los borra y lo informa. Los lotes que quedan son los del inventario que se
        # vuelve a cargar (D-721).
        lotes_antes = set(Lote.objects.values_list("pk", flat=True))
        salida = StringIO()
        call_command("poblar_inventario", "--limpiar", "--cantidad", UNA_PARTE, stdout=salida)

        assert not Descuento.objects.exists()
        assert not lotes_antes & set(Lote.objects.values_list("pk", flat=True))
        assert "descuentos" in salida.getvalue().lower()
        assert Producto.objects.exists()
